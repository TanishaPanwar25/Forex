from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AuthenticationFlowTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="advisor@example.com",
            employee_id="EMP-1001",
            password="secure-test-password",
            first_name="Forex",
            last_name="Advisor",
        )

    def test_dashboard_requires_an_authenticated_session(self):
        response = self.client.get(reverse("dashboard:home"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:sign_in')}?next={reverse('dashboard:home')}",
        )

    def test_employee_id_sign_in_creates_a_session(self):
        response = self.client.post(
            reverse("accounts:sign_in"),
            {"identifier": "EMP-1001", "password": "secure-test-password"},
        )

        self.assertRedirects(response, reverse("dashboard:home"))
        self.assertEqual(self.client.session.get("_auth_user_id"), str(self.user.pk))
        self.assertTrue(self.client.session.get_expire_at_browser_close())

    def test_logout_ends_the_session(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("accounts:sign_out"))

        self.assertRedirects(response, reverse("accounts:sign_in"))
        self.assertNotIn("_auth_user_id", self.client.session)
