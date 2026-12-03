from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q



class TimeStampedModel(models.Model): 
    """Abstract base: adds created_at and updated_at to any model that extends it."""

    created_at = models.DateTimeField(auto_now_add=True) # created initial time 
    updated_at = models.DateTimeField(auto_now=True) # creat updated time 

    class Meta: # class mentioned as abstract
        abstract = True


class AuditLog(models.Model):
    """A permanent record of an important action: who did it, to what, and when.
    One generic table serves attendance, marks, downloads and future features."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        on_delete=models.SET_NULL,
        related_name="audit_entries",
    )
    action = models.CharField(max_length=50)  # for example "attendance.mark"
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=50)
    details = models.JSONField(default=dict, blank=True)  # for example {"via": "substitute"}
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["model_name", "object_id"])]

    def __str__(self):
        return f"{self.created_at:%d-%m-%Y %H:%M} {self.actor} {self.action}"


class SchoolSettings(TimeStampedModel):
    """Exactly one row of school-wide settings that Management can change."""

    attendance_threshold_percent = models.PositiveSmallIntegerField(
        default=75, validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    answer_sheet_window_days = models.PositiveSmallIntegerField(
        default=7, validators=[MinValueValidator(1), MaxValueValidator(60)]
    )
    max_answer_sheet_mb = models.PositiveSmallIntegerField(
        default=10, validators=[MinValueValidator(1), MaxValueValidator(50)]
    )

    class Meta:
        verbose_name_plural = "school settings"
        constraints = [
            models.CheckConstraint(condition=Q(pk=1), name="settings_single_row"),
        ]

    def save(self, *args, **kwargs):
        self.pk = 1  # always the same row, so a second one cannot exist
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        """Return the settings row, creating it with defaults on first use."""
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return "School settings"