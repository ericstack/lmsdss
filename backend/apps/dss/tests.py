from datetime import date, timedelta

from rest_framework.test import APITestCase

from apps.catalog.models import Book
from apps.circulation.models import Borrowing, BorrowItem
from apps.members.models import User


class DssTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_superuser("admin", "pw")
        book = Book.objects.create(book_no="B001", book_title="Pop", book_copies=1, status=1)
        b = Borrowing.objects.create(
            borrow_no="BR1", member_id="S1",
            on_date=date.today() - timedelta(days=10),
            due_date=date.today() - timedelta(days=3), returned=False,
        )
        BorrowItem.objects.create(borrowing=b, book=book, copies=1)

    def setUp(self):
        self.client.force_authenticate(self.user)

    def test_summary_counts_overdue(self):
        res = self.client.get("/api/dss/summary/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["total_books"], 1)
        self.assertEqual(res.data["active_borrowings"], 1)
        self.assertEqual(res.data["overdue"], 1)

    def test_popular_books(self):
        res = self.client.get("/api/dss/popular-books/?days=90")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data[0]["book__book_no"], "B001")

    def test_trend_is_gap_filled_series(self):
        res = self.client.get("/api/dss/trend/?days=14")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 14)  # one point per day, gaps filled
        self.assertEqual(sum(p["count"] for p in res.data), 1)  # the one seeded borrowing

    def test_category_distribution(self):
        res = self.client.get("/api/dss/categories/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data[0]["count"], 1)
        self.assertEqual(res.data[0]["category"], "Uncategorized")  # seeded book has no category
