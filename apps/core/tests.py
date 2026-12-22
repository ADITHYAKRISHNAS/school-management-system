from .menu import MENU_ITEMS
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Role

from .testing import make_user

DASHBOARDS = {
    Role.MANAGEMENT: "core/dashboards/management.html",
    Role.PRINCIPAL: "core/dashboards/principal.html",
    Role.TEACHER: "core/dashboards/teacher.html",
    Role.STAFF: "core/dashboards/staff.html",
    Role.STUDENT: "core/dashboards/student.html",
    Role.PARENT: "core/dashboards/parent.html",
}


class DashboardTests(TestCase):
    url = reverse("core:dashboard")

    def test_each_role_sees_its_own_dashboard(self):
        """FR-1.2: after login, each role gets the dashboard for its role."""
        for role, template in DASHBOARDS.items():
            with self.subTest(role=role):
                self.client.force_login(make_user(role))
                response = self.client.get(self.url)
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template)
                self.client.logout()

    def test_user_without_a_role_is_denied(self):
        """FR-1.3: an empty role is denied by default."""
        self.client.force_login(make_user("", username="norole"))
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, "403.html")

    def test_anonymous_visitor_is_sent_to_login(self):
        """FR-1.3: a logged-out visitor goes to login, then back."""
        response = self.client.get(self.url)
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.url}",
        )


class MenuTests(TestCase):
    def setUp(self):
        # Create each role's user once, so usernames never repeat.
        self.users = {role: make_user(role, username=f"m_{role}") for role in Role.values}

    def test_each_role_sees_only_its_own_links(self):
        """UI-1: the menu shows only what the role may use."""
        for role, user in self.users.items():
            with self.subTest(role=role):
                self.client.force_login(user)
                response = self.client.get(reverse("core:dashboard"))
                shown = [i["label"] for i in response.context["menu_items"]]
                expected = [i.label for i in MENU_ITEMS if role in i.roles]
                self.assertEqual(shown, expected)
                self.client.logout()

    def test_menu_matches_the_lock(self):
        """The menu and @role_required must agree for every item and role."""
        for item in MENU_ITEMS:
            url = reverse(item.url_name)
            for role, user in self.users.items():
                with self.subTest(item=item.label, role=role):
                    self.client.force_login(user)
                    expected = 200 if role in item.roles else 403
                    self.assertEqual(self.client.get(url).status_code, expected)
                    self.client.logout()

    def test_user_without_a_role_has_an_empty_menu(self):
        user = make_user("", username="norole")
        self.client.force_login(user)
        response = self.client.get(reverse("accounts:password_change"))
        self.assertEqual(response.context["menu_items"], [])