from getpass import getpass

from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand, CommandError

from IR.models import Login


class Command(BaseCommand):
    help = 'Create an admin account for the web dashboard.'

    def handle(self, *args, **options):
        username = input('Username: ').strip()
        password = getpass('Password (at least 8 characters): ')
        if not username or len(password) < 8:
            raise CommandError('Enter a username and a password of at least 8 characters.')
        if Login.objects.filter(username=username).exists():
            raise CommandError('That username is already taken.')
        Login.objects.create(username=username, password=make_password(password), type='admin')
        self.stdout.write(self.style.SUCCESS(f'Admin "{username}" created.'))
