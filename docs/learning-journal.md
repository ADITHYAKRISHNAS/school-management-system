# Learning Journal

## Day 1

- Did: created the repo, docs folder and empty document files.
- Learned: why a project keeps its decisions in writing.
- Confused: (write what actually confused you, even if small)
- Designed UI mockups for 3 screens and mapped them to SRS requirements.

## Day 2

- Created the Django project and learned what each file does.
- Created nine apps. Fixed a missing-files problem by reading the git history and merging the setup branch.
- Decided how to fix each gap; learned to store facts and calculate conclusions.
- Created account app migration and done super admin

## Day 3

- A form check only protects one page, but a database constraint protects
  the data no matter how it is saved.

## Day 4

- Account and academic structure models under Unreleased.
- An audit log must be append-only because if entries can be edited or deleted, it can no longer prove who did what, so nobody can trust it.


## Day 5
- Released v0.1.0. Learned why to test the README from a fresh clone.


## Day 6

- Learned that a secret pushed to GitHub stays in the history forever, so the fix is to change the key, not just delete it.

## Day 7

- `{% csrf_token %}` adds a hidden one-time code to a form, so Django can reject forms submitted by other websites.

## Day 8
- Logout is a POST form with {% csrf_token %}, and Django's LogoutView rejects GET with 405. Typing /accounts/logout/ in the address bar sends a GET, so it fails. A forged form on another site sends a POST but can't read the token, so Django rejects it with 403.

## Day 9
- Hiding a link only stops someone from clicking it. They can still type the page's address, so the server must check the role on every request.

- A password change ends other sessions because Django stores a fingerprint of the password hash in each session. When the password changes, the fingerprints no longer match, so a forgotten login on a shared computer stops working, and only the browser that made the change stays signed in.

##  Day 10

- Learned that the lockout is checked before the password, so a locked-out attacker can't tell whether a guess was right.

## Day 11
- A test that can't fail proves nothing. To check a test is real, I break the code on purpose (for example, remove @role_required) and confirm the test goes red, then restore it.