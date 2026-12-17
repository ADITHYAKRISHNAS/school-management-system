# School Management System

A web application for managing a school's students, staff, attendance,
exams, assignments, leave and announcements, with role-based access for
six user types.

## Status
Version 0.2.0: login and access control. Users sign in and see a dashboard
for their role. Every protected page is checked on the server. Feature
pages arrive from v0.3.

## Running the tests
    python manage.py test

## Tech stack
Django 5.2 LTS, HTML, CSS, vanilla JavaScript, SQLite (PostgreSQL planned).

## Roles
Management, Principal, Teacher, Non-Teaching Staff, Student, Parent.

## Documentation
- Requirements: docs/ (SRS)
- Design: docs/ (ER diagram, data flow diagram)
- Decisions: docs/decisions/
- Progress: CHANGELOG.md and the SMS Development project board
- UI mockups: docs/design/ (login, management dashboard, teacher attendance)

## Setup
Instructions will be added once the project runs.

Copy-Item .env.example .env
(edit .env and set SECRET_KEY to a new random value)