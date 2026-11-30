# ER Diagram Review against SRS v1.0

Reviewed: docs/diagrams/ER_Diagram_HD.png against SRS section 3 and 6.
Method: for each requirement, find the table or field that supports it.

## A. Missing from the ER diagram
| # | Requirement | Gap |
|---|---|---|
| A1 | FR-5.5 grading scale | No table for grade boundaries (Management defines them) |
| A2 | FR-4.8, FR-10.2, FR-10.6 | No place for settings: attendance threshold (75%), request window (7 days), max PDF size (10 MB) |
| A3 | FR-9.1 parent requests leave for a child | LEAVE_REQUEST has only applicant and approver, so it cannot say "this leave is for student X, submitted by parent Y" |
| A4 | FR-7.1 announcements to selected roles or classes | ANNOUNCEMENT has one "audience" field, which cannot hold several roles or classes |
| A5 | FR-2.2 guardian details | STUDENT_PROFILE has no guardian field |
| A6 | FR-2.4 non-teaching staff contact number | STAFF_PROFILE has no contact field |
| A7 | FR-4.14 audit: assigned teacher, substitute or Management | ATTENDANCE records marked_by but not in what capacity |
| A8 | FR-4.9, FR-9.8 "On Leave" | Must be a valid attendance status |

## B. Present but needs changing
| # | Item | Problem |
|---|---|---|
| B1 | CLASS_SUBJECT.is_class_teacher | A true/false flag cannot guarantee one class teacher per class (FR-3.4). Better: a class_teacher field on CLASS |
| B2 | PARENT_PROFILE.relation | Relation (father, mother, guardian) differs per child, so it belongs on STUDENT_PARENT |
| B3 | SUBSTITUTE_ASSIGNMENT links to class_subject | FR-4.10 substitutes a teacher for a class on a date range, and attendance is per class, so it should link to the class |
| B4 | ATTENDANCE has two nullable keys (student, staff) | Needs a rule that exactly one is filled, plus a unique rule per person per date |
| B5 | MARK.grade stored as a field | FR-5.5 says calculate. Stored grades go stale when the scale changes |
| B6 | EXAM has class_id and academic_year_id | The class already belongs to a year, so this is duplicated data |
| B7 | ENROLLMENT links student and class only | One class per student per year cannot be enforced without the year |
| B8 | ACADEMIC_YEAR has no "current" marker | The system needs to know which year is active |
| B9 | LEAVE_REQUEST missing fields | Needs cancelled status, decision date (FR-9.11), optional attachment (FR-9.1) |
| B10 | ANSWER_SHEET_REQUEST missing fields | Needs reviewed_at, uploaded_by |

## C. Correct, keep as is
USER with role, one profile per user, STUDENT_PARENT link table,
ENROLLMENT as its own table, EXAM_SUBJECT (max marks per subject,
FR-5.1), MARK per student per exam subject, AUDIT_LOG, ASSIGNMENT,
CLASS_SUBJECT as the teacher-to-subject-to-class link.

## D. Not stored in the database
- Dashboards and reports (FR-8.x): calculated from existing tables.
- Leave approver routing (FR-9.3): a rule in code.
- Login lockout (FR-1.7): handled by a library or a small extra table.
- "Subjects taught" for a teacher (FR-2.3): derived from CLASS_SUBJECT.

## E. Note on the SRS
The SRS jumps from section 3 to section 6. Sections 4 and 5 are
presumably the diagrams, now in docs/diagrams/.