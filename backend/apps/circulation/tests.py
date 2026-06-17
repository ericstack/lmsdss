from datetime import date, timedelta

from rest_framework.test import APITestCase

from apps.catalog.models import Book
from apps.members.models import User

from .models import Borrowing, OverDue


class CirculationFlowTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_superuser("staff", "pw")
        cls.b1 = Book.objects.create(book_no="B001", book_title="Clean Code", book_copies=2, status=1)
        cls.b2 = Book.objects.create(book_no="B002", book_title="Algorithms", book_copies=1, status=1)

    def setUp(self):
        self.client.force_authenticate(self.user)

    def _issue(self, items, member="S001"):
        return self.client.post("/api/borrowings/", {
            "member_id": member,
            "on_date": str(date.today()),
            "due_date": str(date.today() + timedelta(days=7)),
            "items": items,
        }, format="json")

    def test_issue_creates_borrowing_with_auto_number(self):
        res = self._issue([{"book": self.b1.id, "copies": 1}])
        self.assertEqual(res.status_code, 201, res.content)
        self.assertTrue(res.data["borrow_no"].startswith("BR"))
        self.assertEqual(len(res.data["items"]), 1)

    def test_availability_decrements_and_blocks_over_issue(self):
        self._issue([{"book": self.b2.id, "copies": 1}])
        self.b2.refresh_from_db()
        self.assertEqual(self.b2.copies_available, 0)
        res = self._issue([{"book": self.b2.id, "copies": 1}], member="S002")
        self.assertEqual(res.status_code, 400)
        self.assertIn("available", str(res.data).lower())

    def test_return_restores_availability(self):
        res = self._issue([{"book": self.b1.id, "copies": 2}])
        bid = res.data["id"]
        self.assertEqual(Book.objects.get(pk=self.b1.id).copies_available, 0)
        ret = self.client.post(f"/api/borrowings/{bid}/return_book/")
        self.assertEqual(ret.status_code, 200)
        self.assertTrue(ret.data["returned"])
        self.assertEqual(Book.objects.get(pk=self.b1.id).copies_available, 2)

    def test_double_return_is_rejected(self):
        bid = self._issue([{"book": self.b1.id, "copies": 1}]).data["id"]
        self.client.post(f"/api/borrowings/{bid}/return_book/")
        again = self.client.post(f"/api/borrowings/{bid}/return_book/")
        self.assertEqual(again.status_code, 400)

    def test_reserve_sets_activity(self):
        res = self.client.post("/api/borrowings/reserve/", {
            "member_id": "S001",
            "on_date": str(date.today()),
            "due_date": str(date.today() + timedelta(days=3)),
            "items": [{"book": self.b1.id, "copies": 1}],
        }, format="json")
        self.assertEqual(res.status_code, 201, res.content)
        self.assertEqual(res.data["activity"], Borrowing.Activity.RESERVED)

    def test_date_range_filter(self):
        self._issue([{"book": self.b1.id, "copies": 1}])
        future = str(date.today() + timedelta(days=1))
        empty = self.client.get(f"/api/borrowings/?from_date={future}")
        self.assertEqual(empty.data["count"], 0)
        today = self.client.get(f"/api/borrowings/?from_date={date.today()}")
        self.assertEqual(today.data["count"], 1)

    def test_requires_authentication(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/borrowings/").status_code, 401)

    def test_member_sees_only_own_borrowings(self):
        self._issue([{"book": self.b1.id, "copies": 1}], member="MINE")
        self._issue([{"book": self.b2.id, "copies": 1}], member="OTHER")
        member = User.objects.create_user("MINE", "pw", access=User.Access.STUDENT)
        self.client.force_authenticate(member)
        res = self.client.get("/api/borrowings/")
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["member_id"], "MINE")
