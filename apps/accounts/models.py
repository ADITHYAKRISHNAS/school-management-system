from django.contrib.auth.models import AbstractUser, UserManager # defult and and user
from django.db import models
from apps.core.models import TimeStampedModel #time stamped imported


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


class Gender(models.TextChoices):
    MALE = "M", "Male"
    FEMALE = "F", "Female"
    OTHER = "O", "Other"


class StudentProfile(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.PROTECT, related_name="student_profile")
    admission_no = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=150)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=Gender.choices)
    guardian_name = models.CharField(max_length=150)
    contact_number = models.CharField(max_length=15)

    def __str__(self):
        return f"{self.admission_no} - {self.full_name}"


class TeacherProfile(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.PROTECT, related_name="teacher_profile")
    employee_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=150)
    qualification = models.CharField(max_length=150, blank=True)
    contact_number = models.CharField(max_length=15)
    joining_date = models.DateField()

    def __str__(self):
        return f"{self.employee_id} - {self.full_name}"


class StaffProfile(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.PROTECT, related_name="staff_profile")
    employee_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=150)
    designation = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=15)
    responsibilities = models.TextField(blank=True)

    def __str__(self):
        return f"{self.employee_id} - {self.full_name}"


class ParentProfile(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.PROTECT, related_name="parent_profile")
    full_name = models.CharField(max_length=150)
    contact_number = models.CharField(max_length=15)
    students = models.ManyToManyField(
        StudentProfile, through="StudentParentLink", related_name="parents"
    )

    def __str__(self):
        return self.full_name


class StudentParentLink(models.Model):
    """Links one parent to one child. 'relation' lives here because the same
    adult can be a father to one child and a guardian to another."""

    parent = models.ForeignKey(ParentProfile, on_delete=models.CASCADE)
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    relation = models.CharField(max_length=30, default="Guardian")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["parent", "student"], name="uniq_parent_student")
        ]

    def __str__(self):
        return f"{self.parent} -> {self.student} ({self.relation})"

