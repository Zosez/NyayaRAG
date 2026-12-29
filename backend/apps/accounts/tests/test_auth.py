from datetime import timedelta

from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from ..models import User

BASE = "/api/v1/auth/"


class AuthenticationTests(APITestCase):
    def setUp(self):
        self.client.credentials(HTTP_X_NYAYA_CLIENT="web")
        self.form = {
            "fullName": "Maya Rai",
            "email": "Maya@example.com",
            "password": " TestSecret!938 ",
            "confirmPassword": " TestSecret!938 ",
            "acceptedDisclaimer": True,
        }

    def post(self, route, **data):
        return self.client.post(BASE + route + "/", data, format="json")

    def me(self, token):
        return self.client.get(BASE + "me/", HTTP_AUTHORIZATION="Bearer " + str(token))

    def test_lifecycle(self):
        self.assertEqual(self.client.get("/api/v1/health/").status_code, 200)
        self.assertEqual(self.client.get(BASE + "me/").status_code, 401)
        response = self.post("register", **self.form)
        self.assertEqual(response.status_code, 201, response.data)
        user = User.objects.get()
        self.assertTrue(user.password.startswith("bcrypt_sha256$"))
        self.assertTrue(user.check_password(self.form["password"]))
        cookie = response.cookies["nyaya_refresh"]
        self.assertTrue(cookie["httponly"])
        self.assertFalse(cookie["max-age"])
        self.assertEqual(self.me(cookie.value).status_code, 401)
        expired = AccessToken(response.data["access"])
        expired.set_exp(lifetime=timedelta(seconds=-1))
        self.assertEqual(self.me(expired).status_code, 401)
        access = self.post("refresh").data["access"]
        self.assertEqual(
            self.me(access).data,
            {"id": user.pk, "fullName": "Maya Rai", "email": "maya@example.com"},
        )
        self.assertEqual(self.post("logout").status_code, 204)
        self.client.cookies["nyaya_refresh"] = cookie.value
        self.assertEqual(self.post("refresh").status_code, 401)
        self.assertEqual(self.post("logout").status_code, 204)

    def test_validation(self):
        for changes in [
            {"confirmPassword": "wrong"},
            {"acceptedDisclaimer": False},
            {"password": "123", "confirmPassword": "123"},
        ]:
            self.assertEqual(
                self.post("register", **(self.form | changes)).status_code, 400
            )
        self.assertFalse(User.objects.exists())
        self.post("register", **self.form)
        self.form["email"] = "maya@example.com"
        self.assertEqual(self.post("register", **self.form).status_code, 400)

    def test_login(self):
        self.post("register", **self.form)
        credentials = {"email": "MAYA@example.com", "password": self.form["password"]}
        self.assertEqual(
            self.post("login", email=credentials["email"], password="bad").status_code,
            401,
        )
        response = self.post("login", rememberMe=True, **credentials)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.cookies["nyaya_refresh"]["max-age"])
        User.objects.update(is_active=False)
        self.assertEqual(self.post("login", **credentials).status_code, 401)
        self.assertEqual(self.post("refresh").status_code, 401)
        self.assertEqual(self.me(response.data["access"]).status_code, 401)
        User.objects.all().delete()
        self.assertEqual(self.post("refresh").status_code, 401)

    def test_origin(self):
        self.client.credentials(
            HTTP_X_NYAYA_CLIENT="web", HTTP_ORIGIN="https://invalid.example"
        )
        self.assertEqual(self.post("logout").status_code, 403)
        self.client.credentials()
        self.assertEqual(self.post("logout").status_code, 403)
