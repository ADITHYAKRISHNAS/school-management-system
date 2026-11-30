# ADR-002: Schema changes from the ER review

## Context
docs/er-review.md compared the ER diagram with SRS v1.0 and found gaps.
The ER diagram stays as the original sketch. This ADR records where the
implemented database differs, and why.

## Decisions
1. Class teacher is a field on the class table (FR-3.4). The
   is_class_teacher flag is removed.
2. The parent-to-child relation (father, mother, guardian) is stored on
   the student-parent link table.
3. Attendance uses two tables, StudentAttendance and StaffAttendance,
   each unique per person per date. Both record marked_via
   (teacher, substitute, management). Status values: Present, Absent,
   Late, On Leave.
4. A substitute assignment links a substitute teacher to a class for a
   date range.
5. Grades are calculated, not stored. A GradeBand table defines the
   scale (FR-5.5).
6. Exam does not store academic year; it is reached through the class.
7. Enrollment is unique per student per academic year.
8. Academic year has is_current, and only one year can be current.
9. A single SchoolSettings row holds the attendance threshold,
   answer-sheet request window and maximum PDF size.
10. Leave request has an optional student, a Cancelled status,
    decided_at and an optional attachment.
11. Announcement has an audience type, a roles list and a many-to-many
    link to classes.

## Alternatives rejected
- One attendance table with nullable student and staff keys: needs an
  "exactly one" rule and complicates every query.
- Storing the grade on each mark: goes stale when the scale changes.

## Consequences
- The models in milestone v0.1 follow this ADR, not the ER image.
- The ER diagram should be redrawn after milestone v0.1 so the
  documentation matches the code.