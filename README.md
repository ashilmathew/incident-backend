# Incident Reporting System

A Django backend for reporting crimes and emergencies. The public sends reports from a mobile app, and administrators and law enforcement handle them on a web dashboard. This was my B.Tech final year project.

> This repo holds the Django server and web dashboard. The mobile app is not included.

## What each user can do

| User | Where | What they can do |
|---|---|---|
| Public | Mobile app | Report crimes and emergencies with a location, track their status, view hot spots and safe spots, send complaints and feedback |
| Emergency staff | Mobile app | See pending emergencies, mark them completed, share their location |
| Law enforcement | Web | Handle crime reports, mark hot spots and safe spots, view the crime forecast |
| Admin | Web | Add and block staff, view users, reply to complaints, read feedback |

## Screenshots

**Crime forecast**

![Forecast page with trend charts for six crime categories](docs/forecast.png)

**Crime reports** (demo data)

![Crime reports page with a list of pending reports](docs/crime-reports.png)

## Crime forecast

The Forecasting page fits a linear regression to the last 30 days of data for each crime category, then predicts the next day's count. It shows a table and trend charts.

The data in `IR/data/daily_counts.csv` is daily totals from the public San Francisco crime dataset (2003 to 2015). It is sample data for the demo, not reports from this app. A straight line is a simple baseline that ignores weekly patterns, so treat the forecast as a demonstration.

## Built with

Python, Django, pandas, scikit-learn, Matplotlib, SQLite or MySQL, Bootstrap

## Run it locally

You need Python 3.10 or newer.

```bash
git clone https://github.com/ashilmathew/incident-backend.git
cd incident-backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py create_admin
python manage.py runserver
```

Open http://127.0.0.1:8000 and log in with the admin account you created. From there you can add law enforcement and emergency staff.

It uses SQLite by default. For MySQL, install `mysqlclient` and set `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` and `DB_PORT` as environment variables.

## Run the tests

```bash
python manage.py test
```

## Known limitations

- The mobile API identifies users by an ID sent with each request, with no login token. Add token authentication before putting this on a public server.
- Crime reports store the reporter's ID in Base64, which is encoding and not encryption.

## Credits

The dashboard uses a free template from [BootstrapDash](https://www.bootstrapdash.com/), distributed by [ThemeWagon](https://www.themewagon.com/). The login page is based on the Login V18 template.
