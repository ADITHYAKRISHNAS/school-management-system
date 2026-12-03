from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q

from apps.accounts.models import StudentProfile, TeacherProfile
from apps.core.models import TimeStampedModel


class AcademicYear(TimeStampedModel):
    """One school session, for example 2026-27."""

    name = models.CharField(max_length=20, unique=True)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ["-start_date"]
        constraints = [
            # Only one row may have is_current=True.
            models.UniqueConstraint(
                fields=["is_current"],
                condition=Q(is_current=True),
                name="only_one_current_year",
            ),
            models.CheckConstraint(
                condition=Q(end_date__gt=F("start_date")),
                name="year_end_after_start",
            ),
        ]

    def __str__(self):
        return self.name


class SchoolClass(TimeStampedModel):
    """A class and section in one academic year, for example 8-A in 2026-27.
    Named SchoolClass because 'class' is a reserved word in Python."""

    academic_year = models.ForeignKey(
        AcademicYear, on_delete=models.PROTECT, related_name="classes"
    )
    name = models.CharField(max_length=20)
    section = models.CharField(max_length=5)
    class_teacher = models.ForeignKey(
        TeacherProfile,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="class_teacher_of",
    )

    class Meta:
        ordering = ["name", "section"]
        verbose_name_plural = "school classes"
        constraints = [
            models.UniqueConstraint(
                fields=["academic_year", "name", "section"],
                name="uniq_class_per_year",
            )
        ]

    def __str__(self):
        return f"{self.name}-{self.section} ({self.academic_year})"


class Subject(TimeStampedModel):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class ClassSubject(TimeStampedModel):
    """One row means: this subject is taught in this class by this teacher.
    The teacher is optional so a subject can be added before one is assigned."""

    school_class = models.ForeignKey(
        SchoolClass, on_delete=models.CASCADE, related_name="class_subjects"
    )
    subject = models.ForeignKey(
        Subject, on_delete=models.PROTECT, related_name="class_subjects"
    )
    teacher = models.ForeignKey(
        TeacherProfile,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="class_subjects",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["school_class", "subject"], name="uniq_subject_per_class"
            )
        ]

    def __str__(self):
        return f"{self.subject.name} - {self.school_class}"


class Enrollment(TimeStampedModel):
    """A student's place in a class for one academic year.
    One row per student per year, so promotion keeps history."""

    student = models.ForeignKey(
        StudentProfile, on_delete=models.PROTECT, related_name="enrollments"
    )
    school_class = models.ForeignKey(
        SchoolClass, on_delete=models.PROTECT, related_name="enrollments"
    )
    academic_year = models.ForeignKey(
        AcademicYear, on_delete=models.PROTECT, related_name="enrollments"
    )
    roll_number = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "academic_year"], name="one_class_per_year"
            ),
            models.UniqueConstraint(
                fields=["school_class", "roll_number"],
                condition=Q(roll_number__isnull=False),
                name="uniq_roll_per_class",
            ),
        ]

    def clean(self):
        # The class already belongs to a year, so the two must agree.
        if self.school_class_id and self.academic_year_id:
            if self.school_class.academic_year_id != self.academic_year_id:
                raise ValidationError(
                    "This class does not belong to the selected academic year."
                )

    def __str__(self):
        return f"{self.student} -> {self.school_class}"

