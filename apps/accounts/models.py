from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class Role(models.TextChoices):
    MANAGEMENT = "management", "Management"
    PRINCIPAL = "principal", "Principal"
    TEACHER = "teacher", "Teacher"
    STAFF = "staff", "Non-Teaching Staff"
    STUDENT = "student", "Student"
    PARENT = "parent", "Parent"


class SMSUserManager(UserManager):
    """Makes accounts created with createsuperuser get the Management role."""

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("role", Role.MANAGEMENT)
        return super().create_superuser(username, email, password, **extra_fields)


class User(AbstractUser):
    """One account, one role. Accounts are created by Management only."""

    role = models.CharField(max_length=20, choices=Role.choices)

    objects = SMSUserManager()

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"