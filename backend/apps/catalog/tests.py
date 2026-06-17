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

    def test_search_by_author_name_no_duplicates(self):
        a = Author.objects.create(author_name="Donald Knuth")
        b1 = Book.objects.create(book_no="K1", book_title="TAOCP v1", book_copies=1, status=1)
        b2 = Book.objects.create(book_no="K2", book_title="TAOCP v2", book_copies=1, status=1)
        co = Author.objects.create(author_name="Knuth Coauthor")
        for bk in (b1, b2):
            bk.authors.add(a, co)  # two matching authors → must not duplicate the book
        res = self.client.get("/api/books/?search=Knuth")
        ids = [b["id"] for b in res.data["results"]]
        self.assertEqual(sorted(ids), sorted([b1.id, b2.id]))
        self.assertEqual(len(ids), len(set(ids)))

    def test_patch_and_delete(self):
        b = Book.objects.create(book_no="B2", book_title="X", book_copies=1, status=1)
        patch = self.client.patch(f"/api/books/{b.id}/", {"book_copies": 9}, format="json")
        self.assertEqual(patch.data["book_copies"], 9)
        self.assertEqual(self.client.delete(f"/api/books/{b.id}/").status_code, 204)
