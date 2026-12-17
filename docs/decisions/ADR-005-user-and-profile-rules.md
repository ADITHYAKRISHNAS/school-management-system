# ADR-005: One role per account, fixed at creation, with a matching profile

## Decision
1. An account's role cannot be changed after creation. To change a role,
   deactivate the account and create a new one.
2. The create-user form saves the user and the profile for that role in
   one atomic transaction.
3. Management and Principal accounts have no profile table.

## Why
- A role change would orphan the old profile and confuse history.
- A user without a profile is an incomplete account, so partial saves
  must be impossible.
- It closes the gap noted in the account models: nothing stopped a
  Teacher account having a Student profile.

## Alternatives rejected
- Editable role with profile migration: complex, and breaks history.
- Creating the user first and the profile later: allows half-built accounts.

## Consequences
- The role field is read-only on the edit form.
- Forms and views must choose the profile type from the role.
- Tests must cover every role/profile combination.