import hashlib

from django.contrib.auth import authenticate
from rest_framework.test import APITestCase

from .models import Faculty, Student, User


class AuthAndUpgradeTests(APITestCase):
    def test_jwt_login_returns_tokens(self):
        User.objects.create_user("alice", "secret")
        res = self.client.post("/api/auth/login/", {"username": "alice", "password": "secret"}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    def test_legacy_md5_password_authenticates_and_upgrades(self):
        u = User(username="legacy")
        u.password = "unsalted_md5$" + hashlib.md5(b"oldpass").hexdigest()
        u.save()
        # Authenticates against the legacy hash...
        self.assertIsNotNone(authenticate(username="legacy", password="oldpass"))
        # ...and is rehashed to the default (PBKDF2) on the way in.
        u.refresh_from_db()
        self.assertTrue(u.password.startswith("pbkdf2"))


class FacultyAutoUserSignalTests(APITestCase):
    def test_creating_faculty_provisions_user(self):
        Faculty.objects.create(faculty_no="FAC-9", faculty_name="Prof Y")
        user = User.objects.filter(username="FAC-9").first()
        self.assertIsNotNone(user)
        self.assertEqual(user.access, User.Access.FACULTY)

    def test_faculty_with_md5_passcode_can_login(self):
        Faculty.objects.create(
            faculty_no="FAC-10", faculty_name="Prof Z",
            passcode=hashlib.md5(b"pin").hexdigest(),
        )
        self.assertIsNotNone(authenticate(username="FAC-10", password="pin"))


class MeEndpointTests(APITestCase):
    def test_me_flags_member_vs_staff(self):
        staff = User.objects.create_superuser("admin", "pw")
        self.client.force_authenticate(staff)
        self.assertFalse(self.client.get("/api/auth/me/").data["is_member"])

        member = User.objects.create_user("2021-1", "pw", access=User.Access.STUDENT)
        self.client.force_authenticate(member)
        data = self.client.get("/api/auth/me/").data
        self.assertTrue(data["is_member"])
        self.assertEqual(data["access_label"], "Student")


class StudentApiTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(User.objects.create_superuser("admin", "pw"))

    def test_crud_and_id_search(self):
        create = self.client.post("/api/students/", {
            "student_id": "2021-1", "student_name": "Alice", "year_level": 1,
        }, format="json")
        self.assertEqual(create.status_code, 201, create.content)
        sid = create.data["id"]
        # search by numeric id (=id exact)
        found = self.client.get(f"/api/students/?search={sid}")
        self.assertEqual(found.data["count"], 1)
        # passcode is write-only
        self.assertNotIn("passcode", create.data)
        # delete
        self.assertEqual(self.client.delete(f"/api/students/{sid}/").status_code, 204)
        self.assertFalse(Student.objects.filter(pk=sid).exists())
