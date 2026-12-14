# ADR-003: Role checks in one decorator, deny by default

## Decision
Every protected view uses @role_required(...) from apps/core/permissions.py.
Logged-out visitors are redirected to login. Logged-in users with a role
not in the list get 403.

## Why
NFR-6 requires server-side enforcement on every view. One decorator means
one place to read, test and fix the rule.

## Alternatives rejected
- Checking roles by hand inside each view: easy to forget, easy to get
  subtly different.
- Hiding menu items only: hides a button, not the page.
- Letting superusers bypass the check: a second hidden way in.

## Consequences
- Every new view must name its allowed roles. A view without the decorator
  is a bug, and permission tests will catch it (v0.2, Issue 7).
- Object-level rules (own child, own class) are written inside each feature.
- Public views (login, logout) are the only exceptions, on purpose.