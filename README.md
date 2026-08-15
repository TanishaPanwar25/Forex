# Forex CRM

Django 5 template-integration foundation for the supplied Dasher Bootstrap admin source.

## Run locally

```powershell
cd forex_crm
.\.venv\Scripts\Activate.ps1
python manage.py runserver
```

Open `http://127.0.0.1:8000/` for the dashboard. Authentication presentation routes are under `/auth/`.

## Scope

This project intentionally contains no application models, migrations, database operations, authentication logic, APIs, CRUD operations, or fake data. It is ready for the next implementation phase after approval.

## Front-end assets

The supplied compiled Dasher theme and source assets are in `static/assets`. The original archive omitted its `node_modules` directory, so missing browser libraries are loaded from official jsDelivr CDN URLs in the shared includes and dashboard template. No page has a `node_modules` browser path.
