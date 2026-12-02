# CAR RENTAL MANAGEMENT SYSTEM

Drivewell is a Django and SQLite car rental project with customer accounts, a local image fleet, date-based booking requests, payment preference records, a receipt view, contact form, and staff dashboard. The included photos are the original user-provided files. The seed fleet reuses some of those images for sample makes where a separate photo was not supplied; the image is not a verified photo of every listed model.

## Requirements

- Python 3.10 or later
- pip

## Install and run (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_cars
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The staff dashboard is at `/fleet-admin/`; sign in with a staff account. Django's `/admin/` provides full car create/edit/delete, image upload, availability controls, customer and contact management, and booking administration. `seed_cars` can be rerun safely.

## Features

- Register, log in, log out, edit profile, and view booking history.
- Search and filter available cars by name, brand, fuel, transmission, and city.
- Car detail and booking flow with date validation, automatic per-day total, and overlapping date protection.
- Booking approval and rejection for staff, with customer receipt and cancellation for pending requests.
- Payment method preference recording and booking receipt. This project does not connect to a payment gateway; card/UPI selections remain pending and are not charged.
- Contact submissions stored in SQLite and manageable in Django admin.
- Responsive Bootstrap 5 interface, local media images, and an operations dashboard.

## Images and database

The supplied originals are in `media/cars/`. `MEDIA_URL` and `MEDIA_ROOT` are set in `carrental/settings.py`; Django serves media in development. The application database is `db.sqlite3`, created by migrations. The seed command creates eight sample cars using the supplied photographs.

## Deployment notes

The checked-in settings are development defaults. Before public deployment, set a unique `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, and `DJANGO_ALLOWED_HOSTS`; configure a production-grade static/media server and database backups. Use HTTPS and a real payment provider before accepting online payments.
