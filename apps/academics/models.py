from django.db import models
from django.db.models import F, Q

from apps.accounts.models import TeacherProfile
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