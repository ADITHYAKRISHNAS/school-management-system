# ADR-004: Login lockout with django-axes

## Decision
Use django-axes: lock an account for 15 minutes after 5 consecutive failed
logins, counted per username (FR-1.7). A successful login resets the count.

## Why
Lockout code is security code. A maintained library that hooks into
Django's authentication covers every login path and avoids the common bugs
in home-made counters.

## Alternatives rejected
- A custom attempts table: more to get wrong and more to test.
- Locking by IP address: an attacker who changes IP could guess forever.

## Consequences
- Someone who knows a username can lock that account by failing 5 times
  (a denial of service). Accepted for v1.0. Management can unlock from the
  admin or with axes_reset_username.
- Possible later improvements: lock by username plus IP, notify Management
  of repeated lockouts, add a CAPTCHA.

- A locked account gets HTTP 429 (axes default), not 403.
