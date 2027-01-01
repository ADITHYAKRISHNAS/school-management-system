from unittest.mock import patch

from django.test import Client, TestCase
from django.urls import reverse

from apps.core.models import AuditLog
from apps.core.testing import PASSWORD, make_user

from .models import (
    ParentProfile,
    Role,
    StaffProfile,
    StudentProfile,
    TeacherProfile,
    User,
)

LOGIN = reverse("accounts:login")
NEW_PASSWORD = "Another-Str0ng-Pass!"


def is_signed_in(client):
    return "_auth_user_id" in client.session


class LoginTests(TestCase):
    def test_valid_login_succeeds(self):
        """TC-01 (FR-1.1): a valid username and password sign the user in."""
        make_user(Role.TEACHER, username="anil")
        response = self.client.post(LOGIN, {"username": "anil", "password": PASSWORD})
        self.assertRedirects(response, reverse("core:dashboard"))
        self.assertTrue(is_signed_in(self.client))

    def test_invalid_login_fails(self):
        """TC-02 (FR-1.1): a wrong password does not sign the user in."""
        make_user(Role.TEACHER, username="anil")
        response = self.client.post(LOGIN, {"username": "anil", "password": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(is_signed_in(self.client))

    def test_deactivated_user_cannot_log_in(self):
        """FR-2.7: a deactivated user is refused even with the right password."""
        make_user(Role.STUDENT, username="old", is_active=False)
        self.client.post(LOGIN, {"username": "old", "password": PASSWORD})
        self.assertFalse(is_signed_in(self.client))


class LogoutTests(TestCase):
    def test_post_logs_the_user_out(self):
        """FR-1.4: logout ends the session."""
        self.client.force_login(make_user(Role.TEACHER))
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, LOGIN)
        self.assertFalse(is_signed_in(self.client))

    def test_get_is_not_allowed(self):
        """Logout must be a POST so another site cannot trigger it."""
        self.client.force_login(make_user(Role.TEACHER))
        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(is_signed_in(self.client))


class PasswordChangeTests(TestCase):
    url = reverse("accounts:password_change")

    def test_user_can_change_own_password(self):
        """FR-1.5"""
        user = make_user(Role.TEACHER)
        self.client.force_login(user)
        response = self.client.post(self.url, {
            "old_password": PASSWORD,
            "new_password1": NEW_PASSWORD,
            "new_password2": NEW_PASSWORD,
        })
        self.assertRedirects(response, reverse("core:dashboard"))
        user.refresh_from_db()
        self.assertTrue(user.check_password(NEW_PASSWORD))

    def test_wrong_old_password_is_rejected(self):
        """FR-1.5: the old password must be confirmed."""
        user = make_user(Role.TEACHER)
        self.client.force_login(user)
        response = self.client.post(self.url, {
            "old_password": "not-my-password",
            "new_password1": NEW_PASSWORD,
            "new_password2": NEW_PASSWORD,
        })
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.check_password(PASSWORD))

    def test_anonymous_visitor_cannot_change_a_password(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(LOGIN, response["Location"])


class ManagementOnlyTests(TestCase):
    """NFR-6: Management-only pages are enforced on the server."""

    def setUp(self):
        self.target = make_user(Role.TEACHER, username="target")
        self.urls = [
            reverse("accounts:user_list"),
            reverse("accounts:reset_password", args=[self.target.pk]),
            reverse("accounts:user_create_choose"),
            reverse("accounts:user_create", args=["teacher"]),
        ]

    def test_every_other_role_gets_403(self):
        """TC-30: no role except Management can open these pages."""
        others = [r for r in Role.values if r != Role.MANAGEMENT]
        for role in others:
            self.client.force_login(make_user(role, username=f"u_{role}"))
            for url in self.urls:
                with self.subTest(role=role, url=url):
                    self.assertEqual(self.client.get(url).status_code, 403)
            self.client.logout()

    def test_user_without_a_role_gets_403(self):
        self.client.force_login(make_user("", username="norole"))
        for url in self.urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_management_can_open_them(self):
        self.client.force_login(make_user(Role.MANAGEMENT))
        for url in self.urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_anonymous_visitor_is_sent_to_login(self):
        for url in self.urls:
            with self.subTest(url=url):
                self.assertRedirects(
                    self.client.get(url), f"{LOGIN}?next={url}"
                )

    def test_a_non_manager_cannot_post_a_reset(self):
        """A 403 on the page must also block the POST that changes data."""
        self.client.force_login(make_user(Role.TEACHER, username="sneaky"))
        self.client.post(self.urls[1], {
            "new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD,
        })
        self.target.refresh_from_db()
        self.assertTrue(self.target.check_password(PASSWORD))


class ManagementResetTests(TestCase):
    """FR-1.6"""

    def setUp(self):
        self.target = make_user(Role.TEACHER, username="target")
        self.manager = make_user(Role.MANAGEMENT)
        self.url = reverse("accounts:reset_password", args=[self.target.pk])
        self.client.force_login(self.manager)

    def reset(self, password):
        return self.client.post(self.url, {
            "new_password1": password, "new_password2": password,
        })

    def test_management_can_reset_a_password(self):
        response = self.reset(NEW_PASSWORD)
        self.assertRedirects(response, reverse("accounts:user_list"))
        self.target.refresh_from_db()
        self.assertTrue(self.target.check_password(NEW_PASSWORD))

    def test_weak_password_is_rejected(self):
        response = self.reset("12345678")
        self.assertEqual(response.status_code, 200)
        self.target.refresh_from_db()
        self.assertTrue(self.target.check_password(PASSWORD))

    def test_reset_is_audited_without_the_password(self):
        """OR-3: who reset whose password is recorded; the password is not."""
        self.reset(NEW_PASSWORD)
        entry = AuditLog.objects.get(action="user.password_reset")
        self.assertEqual(entry.actor, self.manager)
        self.assertEqual(entry.object_id, str(self.target.pk))
        self.assertNotIn(NEW_PASSWORD, str(entry.details))

    def test_reset_ends_the_users_other_sessions(self):
        other_browser = Client()
        other_browser.force_login(self.target)
        self.assertEqual(other_browser.get(reverse("core:dashboard")).status_code, 200)
        self.reset(NEW_PASSWORD)
        response = other_browser.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 302)  # sent back to login

    def test_unknown_user_gives_404(self):
        url = reverse("accounts:reset_password", args=[999999])
        self.assertEqual(self.client.get(url).status_code, 404)


class LockoutTests(TestCase):
    """FR-1.7: 5 consecutive failures lock the account."""

    def setUp(self):
        make_user(Role.STUDENT, username="locky")

    def fail(self, times):
        last = None
        for _ in range(times):
            last = self.client.post(LOGIN, {"username": "locky", "password": "wrong"})
        return last

    def test_fifth_failure_locks_the_account(self):
        response = self.fail(5)
        self.assertEqual(response.status_code, 429)
        self.assertTemplateUsed(response, "accounts/locked.html")

    def test_correct_password_is_refused_while_locked(self):
        self.fail(5)
        response = self.client.post(LOGIN, {"username": "locky", "password": PASSWORD})
        self.assertEqual(response.status_code, 429)
        self.assertFalse(is_signed_in(self.client))

    def test_four_failures_do_not_lock(self):
        self.fail(4)
        response = self.client.post(LOGIN, {"username": "locky", "password": PASSWORD})
        self.assertRedirects(response, reverse("core:dashboard"))

    def test_a_successful_login_resets_the_count(self):
        """'Consecutive' failures: 4 bad, 1 good, 4 bad does not lock."""
        self.fail(4)
        self.client.post(LOGIN, {"username": "locky", "password": PASSWORD})
        self.client.post(reverse("accounts:logout"))
        self.fail(4)
        response = self.client.post(LOGIN, {"username": "locky", "password": PASSWORD})
        self.assertRedirects(response, reverse("core:dashboard"))

TEACHER_DATA = {
    "username": "newteacher",
    "password1": NEW_PASSWORD,
    "password2": NEW_PASSWORD,
    "employee_id": "T001",
    "full_name": "Anil Kumar",
    "qualification": "M.Sc",
    "contact_number": "9876543210",
    "joining_date": "2020-06-01",
}
STUDENT_DATA = {
    "username": "newstudent",
    "password1": NEW_PASSWORD,
    "password2": NEW_PASSWORD,
    "admission_no": "A100",
    "full_name": "Asha Nair",
    "date_of_birth": "2012-04-10",
    "gender": "F",
    "guardian_name": "Meena Nair",
    "contact_number": "9876500000",
}


class UserCreateTests(TestCase):
    """FR-2.1 to FR-2.4 and ADR-005."""

    def setUp(self):
        self.client.force_login(make_user(Role.MANAGEMENT))

    def create(self, role, data):
        return self.client.post(reverse("accounts:user_create", args=[role]), data)

    def test_teacher_account_and_profile_are_created_together(self):
        response = self.create(Role.TEACHER, TEACHER_DATA)
        self.assertRedirects(response, reverse("accounts:user_list"))
        user = User.objects.get(username="newteacher")
        self.assertEqual(user.role, Role.TEACHER)
        self.assertEqual(user.teacher_profile.employee_id, "T001")
        self.assertTrue(user.check_password(NEW_PASSWORD))

    def test_student_account_and_profile_are_created_together(self):
        self.create(Role.STUDENT, STUDENT_DATA)
        user = User.objects.get(username="newstudent")
        self.assertEqual(user.role, Role.STUDENT)
        self.assertEqual(user.student_profile.admission_no, "A100")

    def test_management_gets_an_account_but_no_profile(self):
        self.create(Role.MANAGEMENT, {
            "username": "boss", "password1": NEW_PASSWORD, "password2": NEW_PASSWORD,
        })
        self.assertTrue(User.objects.filter(username="boss", role=Role.MANAGEMENT).exists())
        for model in (StudentProfile, TeacherProfile, StaffProfile, ParentProfile):
            self.assertEqual(model.objects.count(), 0)

    def test_role_comes_from_the_address_not_the_form(self):
        """A tampered 'role' field must be ignored."""
        self.create(Role.TEACHER, {**TEACHER_DATA, "role": "management"})
        self.assertEqual(User.objects.get(username="newteacher").role, Role.TEACHER)

    def test_duplicate_admission_number_is_rejected_and_nothing_is_saved(self):
        self.create(Role.STUDENT, STUDENT_DATA)
        response = self.create(Role.STUDENT, {**STUDENT_DATA, "username": "second"})
        self.assertEqual(response.status_code, 200)  # form shown again with errors
        self.assertFalse(User.objects.filter(username="second").exists())

    def test_weak_password_is_rejected(self):
        response = self.create(Role.TEACHER, {
            **TEACHER_DATA, "password1": "12345678", "password2": "12345678",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="newteacher").exists())

    def test_mismatched_passwords_are_rejected(self):
        response = self.create(Role.TEACHER, {**TEACHER_DATA, "password2": "Different-Pass-1!"})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="newteacher").exists())

    def test_a_failed_profile_save_leaves_no_account_behind(self):
        """ADR-005: the user and profile are saved in one transaction."""
        with patch.object(TeacherProfile, "save", side_effect=RuntimeError("boom")):
            with self.assertRaises(RuntimeError):
                self.create(Role.TEACHER, TEACHER_DATA)
        self.assertFalse(User.objects.filter(username="newteacher").exists())

    def test_unknown_role_gives_404(self):
        response = self.client.get(reverse("accounts:user_create", args=["wizard"]))
        self.assertEqual(response.status_code, 404)

    def test_creation_is_audited_without_the_password(self):
        self.create(Role.TEACHER, TEACHER_DATA)
        entry = AuditLog.objects.get(action="user.create")
        self.assertEqual(entry.details["username"], "newteacher")
        self.assertNotIn(NEW_PASSWORD, str(entry.details))

    def test_other_roles_cannot_create_accounts(self):
        """NFR-6: blocking the page is not enough, so we test the POST too."""
        others = [r for r in Role.values if r != Role.MANAGEMENT]
        for role in others:
            self.client.force_login(make_user(role, username=f"x_{role}"))
            with self.subTest(role=role):
                self.assertEqual(self.create(Role.TEACHER, TEACHER_DATA).status_code, 403)
        self.assertFalse(User.objects.filter(username="newteacher").exists())