from rest_framework.test import APITestCase

from apps.members.models import User

from .models import Author, Book


class BookApiTests(APITestCase):
    def setUp(self):
        self.client.force_authenticate(User.objects.create_superuser("admin", "pw"))

    def test_create_with_authors_and_computed_fields(self):
        a1 = Author.objects.create(author_name="Ada")
        a2 = Author.objects.create(author_name="Grace")
        res = self.client.post("/api/books/", {
            "book_no": "B1", "book_title": "Test", "book_copies": 3,
            "status": 1, "authors": [a1.id, a2.id],
        }, format="json")
        self.assertEqual(res.status_code, 201, res.content)
        self.assertEqual(sorted(res.data["author_names"]), ["Ada", "Grace"])
        self.assertEqual(res.data["copies_available"], 3)
        self.assertEqual(res.data["status_label"], "New")

    def test_patch_and_delete(self):
        b = Book.objects.create(book_no="B2", book_title="X", book_copies=1, status=1)
        patch = self.client.patch(f"/api/books/{b.id}/", {"book_copies": 9}, format="json")
        self.assertEqual(patch.data["book_copies"], 9)
        self.assertEqual(self.client.delete(f"/api/books/{b.id}/").status_code, 204)
