import shutil
import tempfile

from django.contrib.auth.hashers import make_password
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings

from .models import Login, crime_report, hot_safe_spot, user_reg

MEDIA = tempfile.mkdtemp()


def photo():
    return SimpleUploadedFile('photo.png', b'image')


@override_settings(MEDIA_ROOT=MEDIA)
class IncidentReportingTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        Login.objects.create(username='admin', password=make_password('admin-pass'), type='admin')
        self.web_login('admin', 'admin-pass')
        self.client.post('/insLE', {
            'fn': 'Test', 'ln': 'Officer', 'gen': 'Female', 'em': 'officer@example.com', 'ph': '000',
            'pl': 'Town', 'po': 'Station', 'un': 'officer', 'pwd': 'officer-pass', 'f': photo()})
        self.client.post('/insEmergency', {
            'fn': 'Test', 'ln': 'Medic', 'gen': 'Male', 'em': 'medic@example.com', 'ph': '000',
            'un': 'medic', 'pwd': 'medic-pass', 'f': photo()})
        self.register()
        self.client.get('/logout')
        self.user_id = str(user_reg.objects.get().LOGIN_id)

    def web_login(self, username, password):
        return self.client.post('/login', {'uname': username, 'pass': password})

    def register(self):
        return self.client.post('/registration', {
            'file': photo(), 'Fname': 'Test', 'Lname': 'User', 'place': 'Town', 'phone_number': '000',
            'gender': 'Male', 'email_id': 'user@example.com', 'username': 'user', 'password': 'user-pass',
            'pin': '1', 'post': 'Town'})

    def test_pages_need_the_right_login(self):
        for page in ('/adminhome', '/view_user', '/lehome', '/crime', '/forecast'):
            self.assertRedirects(self.client.get(page), '/')
        self.web_login('officer', 'officer-pass')
        self.assertEqual(self.client.get('/lehome').status_code, 200)
        self.assertRedirects(self.client.get('/adminhome'), '/')

    def test_all_pages_load(self):
        self.web_login('admin', 'admin-pass')
        for page in ('adminhome', 'Emergency', 'LE', 'view_user', 'AddEmergency', 'AddLE', 'complaint', 'fedbk', 'dset', 'Addds'):
            self.assertEqual(self.client.get('/' + page).status_code, 200, page)
        self.web_login('officer', 'officer-pass')
        for page in ('lehome', 'hplace', 'splace', 'Addshplace', 'Addssplace', 'crime', 'ui', 'le_feedback', 'forecast'):
            self.assertEqual(self.client.get('/' + page).status_code, 200, page)

    def test_passwords_are_hashed(self):
        self.assertFalse(Login.objects.filter(password__endswith='-pass').exists())

    def test_duplicate_username_is_rejected(self):
        self.assertEqual(self.register().json()['task'], 'username taken')

    def test_forms_need_a_csrf_token(self):
        response = Client(enforce_csrf_checks=True).post('/login', {'uname': 'admin', 'pass': 'admin-pass'})
        self.assertEqual(response.status_code, 403)

    def test_blocked_officer_loses_access(self):
        self.web_login('officer', 'officer-pass')
        Login.objects.filter(username='officer').update(type='blocked')
        self.assertRedirects(self.client.get('/crime'), '/')

    def test_crime_report_flow(self):
        response = self.client.post('/and_login', {'uname': 'user', 'pswd': 'user-pass'})
        self.assertEqual(response.json()['task'], 'valid')
        self.client.post('/insert_cr', {'lid': self.user_id, 'c': 'Theft', 'd': 'Bike stolen', 'lat': '11.8', 'lon': '75.3'})
        report = crime_report.objects.get()
        self.web_login('officer', 'officer-pass')
        self.assertContains(self.client.get('/crime'), 'Bike stolen')
        self.client.post(f'/update_crime/{report.id}')
        self.assertContains(self.client.get('/ui'), '11.8,75.3')
        self.assertContains(self.client.get(f'/uir/{report.id}'), 'user@example.com')
        response = self.client.post('/viewcl', {'lid': self.user_id})
        self.assertEqual(response.json()[0]['status'], 'solved')

    def test_emergency_complaint_and_feedback_flow(self):
        medic = Login.objects.get(username='medic').id
        self.client.post('/report_emergency', {'lid': self.user_id, 'd': 'Accident', 'lat': '11.8', 'lon': '75.3'})
        waiting = self.client.post('/v_emergency', {'lid': medic, 'lat': '0', 'lon': '0'}).json()
        self.assertEqual(waiting[0]['name'], 'Test User')
        self.client.post('/up_emergency', {'lid': medic, 'eid': waiting[0]['id']})
        self.assertEqual(self.client.post('/view_emergency', {'lid': self.user_id}).json()[0]['status'], 'completed')
        self.client.post('/add_complaints', {'lid': self.user_id, 'complaint': 'Slow response'})
        self.client.post('/add_feed', {'lid': self.user_id, 'f': 'Good', 'r': '4', 'pid': medic})
        self.assertEqual(self.client.post('/v_feed', {'lid': self.user_id}).status_code, 200)
        self.web_login('admin', 'admin-pass')
        self.assertContains(self.client.get('/complaint'), 'Slow response')
        self.assertContains(self.client.get('/fedbk'), 'Test Medic')

    def test_hot_spots(self):
        self.web_login('officer', 'officer-pass')
        self.client.post('/adhp', {'p': 'Bus stand', 'lat': '11.8', 'lon': '75.3'})
        self.assertEqual(self.client.post('/view_hot').status_code, 200)
        self.assertEqual(self.client.get('/view_hot').json()[0]['type'], 'hot')
        spot = hot_safe_spot.objects.get()
        self.assertEqual(self.client.get(f'/deletehp/{spot.id}').status_code, 405)
        self.client.post(f'/deletehp/{spot.id}')
        self.assertFalse(hot_safe_spot.objects.exists())

    def test_forecast_shows_results(self):
        self.web_login('officer', 'officer-pass')
        response = self.client.get('/forecast')
        self.assertContains(response, 'Larceny/Theft')
        self.assertContains(response, 'data:image/png;base64,')
