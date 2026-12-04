## Status
Version 0.1.0: foundation. Setup, user accounts with roles, and the
academic structure exist and are managed through the Django admin.
Login screens and feature pages arrive from v0.2.

## Setup (Windows PowerShell)
    git clone https://github.com/ADITHYAKRISHNAS/school-management-system.git
    cd school-management-system
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Then open http://127.0.0.1:8000/admin/

Development settings only. Production configuration is planned for v1.0.