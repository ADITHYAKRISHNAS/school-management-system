from django import forms
from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError

from .models import (
    ParentProfile,
    Role,
    StaffProfile,
    StudentProfile,
    TeacherProfile,
    User,
)


def date_input():
    """A date picker that also works on phones."""
    return forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")


class AccountForm(forms.ModelForm):
    """The login part: username and a temporary password.
    The role is NOT a field here. The view sets it from the address."""

    password1 = forms.CharField(
        label="Temporary password",
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text=password_validation.password_validators_help_text_html(),
    )
    password2 = forms.CharField(
        label="Repeat password",
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    class Meta:
        model = User
        fields = ["username"]

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p2:
            if p1 != p2:
                self.add_error("password2", "The two passwords do not match.")
            else:
                try:
                    password_validation.validate_password(
                        p1, User(username=cleaned.get("username", ""))
                    )
                except ValidationError as error:
                    self.add_error("password1", error)
        return cleaned


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = [
            "admission_no", "full_name", "date_of_birth",
            "gender", "guardian_name", "contact_number",
        ]
        widgets = {"date_of_birth": date_input()}


class TeacherProfileForm(forms.ModelForm):
    class Meta:
        model = TeacherProfile
        fields = [
            "employee_id", "full_name", "qualification",
            "contact_number", "joining_date",
        ]
        widgets = {"joining_date": date_input()}


class StaffProfileForm(forms.ModelForm):
    class Meta:
        model = StaffProfile
        fields = [
            "employee_id", "full_name", "designation",
            "contact_number", "responsibilities",
        ]


class ParentProfileForm(forms.ModelForm):
    class Meta:
        model = ParentProfile
        fields = ["full_name", "contact_number"]


# Which profile form belongs to which role. Management and Principal have
# no profile (ADR-005), so they are simply not listed. Anything not listed
# gets an account only.
PROFILE_FORMS = {
    Role.STUDENT: StudentProfileForm,
    Role.TEACHER: TeacherProfileForm,
    Role.STAFF: StaffProfileForm,
    Role.PARENT: ParentProfileForm,
}