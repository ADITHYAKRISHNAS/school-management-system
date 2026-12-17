## [0.2.0] - 2026-12-17
### Added
- Login and logout with role-based dashboards
- Base templates, stylesheet and responsive login page
- `role_required` decorator and access-denied page (ADR-003)
- Password change for all users and password reset by Management
- Login lockout after 5 failed attempts for 15 minutes (ADR-004)
- Secrets loaded from `.env`; IST time zone; 30-minute session expiry
- Automated tests for login, permissions, passwords and lockout
- Permissions matrix and test plan

### Known limitations
- Reset passwords are not yet forced to change at next login
- An account can be locked by someone who knows the username

# Changelog [0.1.0]

## Unreleased
- Project documents added
- Django project and app structure created.
- Account and academic structure models under Unreleased.
- Account, academic structure and core models.