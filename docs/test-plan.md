# Test Plan

Run all tests: python manage.py test

## v0.2 Login and roles
| Requirement | Behaviour | Test |
|---|---|---|
| FR-1.1 | Valid login succeeds (TC-01) | LoginTests.test_valid_login_succeeds |
| FR-1.1 | Invalid login fails (TC-02) | LoginTests.test_invalid_login_fails |
| FR-1.2 | Each role gets its own dashboard | DashboardTests.test_each_role_sees_its_own_dashboard |
| FR-1.3 | No role, or not logged in, is denied | DashboardTests, ManagementOnlyTests |
| FR-1.3, NFR-6 | Only Management reaches Management pages (TC-30) | ManagementOnlyTests |
| FR-1.4 | Logout ends the session; GET not allowed | LogoutTests |
| FR-1.5 | Own password change, old password required | PasswordChangeTests |
| FR-1.6 | Management resets; weak passwords rejected; audited | ManagementResetTests |
| FR-1.7 | Lock after 5 failures; correct password refused while locked; count resets on success | LockoutTests |
| FR-2.7 | Deactivated users cannot log in | LoginTests.test_deactivated_user_cannot_log_in |

## v0.3
| UI-1 | Menu shows only permitted links; menu and lock agree | MenuTests |.
| FR-2.1 to FR-2.4, ADR-005 | Account and matching profile created atomically; role fixed by address; audit entry | UserCreateTests |.

## Rule
A new view without @role_required is a bug. Every new feature adds its
permission tests here before it is merged.