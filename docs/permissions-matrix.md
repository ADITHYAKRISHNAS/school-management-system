# Permissions Matrix

Source: SRS section 2.6. Enforced on the server for every view (NFR-6).

## Principles
- Deny by default: a view is forbidden unless it names the roles allowed.
- Role checks use one shared decorator, not copied code.
- Object-level rules (own data, own children, own classes) are enforced
  inside each feature, because they need that feature's data.

## Matrix
| Feature | Management | Principal | Teacher | Non-Teaching | Student | Parent |
|---|---|---|---|---|---|---|
| Manage users, classes, subjects | Full | View | - | - | - | - |
| Student records | Full | View | Own classes (view) | - | Own (view) | Child (view) |
| Student attendance | View and edit | View | Mark for own classes | - | Own (view) | Child (view) |
| Staff attendance | View and edit | View | Own (view) | Own (view) | - | - |
| Exams and marks | Full | View | Enter for own subjects | - | Own (view) | Child (view) |
| Assignments and homework | View | View | Create and edit own | - | View | Child (view) |
| Announcements | Create | Create | Create for own classes | View | View | View |
| Dashboards and reports | Full | Full | Own class summary | - | - | - |

## Decisions
- A user with no role, or an unknown role, is denied everywhere.
- Superusers created with createsuperuser get the Management role.
- Deactivated users (is_active = False) cannot log in.
- Only Management creates, edits and deactivates accounts. Every user may edit permitted fields of their own profile (FR-2.8).