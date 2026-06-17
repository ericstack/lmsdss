"""ETL: migrate the legacy PHP `db_lms` MySQL database into the new Django models.

Reads from the read-only `legacy` DB connection (configured via LEGACY_DB_* env
vars) and writes into the `default` database. Idempotent: re-running updates
existing rows matched on their natural key, so it is safe to run repeatedly while
dialing in the mapping.

Usage:
    python manage.py etl_legacy                 # migrate everything
    python manage.py etl_legacy --only books    # one step
    python manage.py etl_legacy --dry-run       # roll back at the end
    python manage.py etl_legacy --flush         # wipe target tables first

The legacy schema is messy (typos like `contacs`/`maintenace`, comma-separated
author ids, repeated `borrow_no` per book). Each step below documents the
mapping it applies. Steps tolerate missing tables/columns and report what they
skip rather than aborting the whole run.
"""
from contextlib import contextmanager

from django.core.management.base import BaseCommand, CommandError
from django.db import connections, transaction

from apps.catalog.models import Author, Book, Catalogue, Library, Publisher
from apps.circulation.models import (
    ActivityLog,
    BookRequest,
    Borrowing,
    BorrowItem,
)
from apps.engagement.models import Announcement, Feedback, MessageTemplate, Notification
from apps.members.models import Course, Department, Faculty, Student, User


def dictfetch(cursor):
    cols = [c[0] for c in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]


class Command(BaseCommand):
    help = "Migrate the legacy db_lms MySQL database into the new models."

    # Ordered so foreign-key targets are created before the rows that reference them.
    STEPS = [
        "departments", "courses", "authors", "publishers", "catalogues",
        "libraries", "users", "students", "faculty", "books",
        "borrowings", "book_requests", "announcements", "feedback",
        "notifications", "logs", "message_templates",
    ]

    def add_arguments(self, parser):
        parser.add_argument("--only", nargs="+", choices=self.STEPS,
                            help="Run only the named step(s).")
        parser.add_argument("--dry-run", action="store_true",
                            help="Roll back all writes at the end.")
        parser.add_argument("--flush", action="store_true",
                            help="Delete existing target rows before importing.")

    def handle(self, *args, **opts):
        if "legacy" not in connections.databases:
            raise CommandError(
                "No 'legacy' DB configured. Set LEGACY_DB_NAME (and friends) in .env."
            )
        self.legacy = connections["legacy"]
        try:
            self.legacy.cursor()
        except Exception as exc:  # pragma: no cover - connection errors
            raise CommandError(f"Cannot connect to legacy DB: {exc}")

        steps = opts["only"] or self.STEPS
        self.id_maps = {}  # legacy PK -> new instance, per entity

        if opts["flush"]:
            self._flush()

        try:
            with transaction.atomic():
                for step in steps:
                    getattr(self, f"etl_{step}")()
                if opts["dry_run"]:
                    self.stdout.write(self.style.WARNING("Dry run — rolling back."))
                    transaction.set_rollback(True)
        except Exception as exc:
            raise CommandError(f"ETL failed: {exc}")
        self.stdout.write(self.style.SUCCESS("ETL complete."))

    # ---- helpers -----------------------------------------------------------
    def rows(self, sql):
        """Run a query against the legacy DB; return [] if the table is missing."""
        with self.legacy.cursor() as cur:
            try:
                cur.execute(sql)
            except Exception as exc:
                self.stderr.write(self.style.WARNING(f"  skipped ({exc})"))
                return []
            return dictfetch(cur)

    def report(self, name, n):
        self.stdout.write(f"  {name}: {n}")

    def _flush(self):
        self.stdout.write(self.style.WARNING("Flushing target tables…"))
        for model in (BorrowItem, Borrowing, BookRequest, Notification, Feedback,
                      Announcement, ActivityLog, MessageTemplate, Book, Author,
                      Publisher, Catalogue, Library, Student, Faculty, Course,
                      Department):
            model.objects.all().delete()
        User.objects.filter(is_superuser=False).delete()

    @staticmethod
    def _truthy(v):
        return str(v) in ("1", "True", "true")

    # ---- steps -------------------------------------------------------------
    def etl_departments(self):
        m = {}
        for r in self.rows("SELECT * FROM departments"):
            obj, _ = Department.objects.update_or_create(
                department_code=r.get("department_code") or f"D{r.get('dept_id')}",
                defaults={"department_name": r.get("department_name") or ""},
            )
            m[r.get("dept_id")] = obj
        self.id_maps["dept"] = m
        self.report("departments", len(m))

    def etl_courses(self):
        m = {}
        for r in self.rows("SELECT * FROM courses"):
            obj, _ = Course.objects.update_or_create(
                course_code=r.get("course_code") or f"C{r.get('course_id')}",
                defaults={
                    "course_name": r.get("course_name") or "",
                    "num_year": r.get("numYear") or 4,
                    "department_id": r.get("department_code"),
                },
            )
            m[r.get("course_id")] = obj
        self.id_maps["course"] = m
        self.report("courses", len(m))

    def etl_authors(self):
        m = {}
        for r in self.rows("SELECT * FROM authors"):
            obj, _ = Author.objects.update_or_create(
                id=r.get("id"),
                defaults={"author_name": r.get("author_name") or "Unknown"},
            )
            m[r.get("id")] = obj
        self.id_maps["author"] = m
        self.report("authors", len(m))

    def etl_publishers(self):
        m = {}
        for r in self.rows("SELECT * FROM publishers"):
            name = r.get("publisher_name") or r.get("book_publisher") or "Unknown"
            obj, _ = Publisher.objects.update_or_create(
                id=r.get("id"), defaults={"publisher_name": name}
            )
            m[r.get("id")] = obj
        self.id_maps["publisher"] = m
        self.report("publishers", len(m))

    def etl_catalogues(self):
        m = {}
        for r in self.rows("SELECT * FROM catalogue"):
            obj, _ = Catalogue.objects.update_or_create(
                id=r.get("catalogue_id"),
                defaults={
                    "catalogue_no": r.get("catalogue_no") or "",
                    "name": r.get("cataloguename") or "Uncategorized",
                },
            )
            m[r.get("catalogue_id")] = obj
        self.id_maps["catalogue"] = m
        self.report("catalogues", len(m))

    def etl_libraries(self):
        m = {}
        for r in self.rows("SELECT * FROM libraries"):
            obj, _ = Library.objects.update_or_create(
                id=r.get("id"),
                defaults={"library_name": r.get("library_name") or "Library"},
            )
            m[r.get("id")] = obj
        self.id_maps["library"] = m
        self.report("libraries", len(m))

    def etl_users(self):
        n = 0
        for r in self.rows("SELECT * FROM users"):
            dept = self.id_maps.get("dept", {}).get(r.get("department"))
            user, _ = User.objects.update_or_create(
                username=r.get("username"),
                defaults={
                    "access": r.get("access") or User.Access.STAFF,
                    "department": dept,
                    "active": self._truthy(r.get("active", 1)),
                    "is_staff": True,
                    "is_superuser": str(r.get("access")) == "0",
                },
            )
            # Preserve legacy md5 hash so the user can log in and be auto-upgraded.
            legacy_hash = r.get("password") or ""
            if legacy_hash and not user.password.startswith("pbkdf2"):
                user.password = f"unsalted_md5${legacy_hash}"
                user.save(update_fields=["password"])
            n += 1
        self.report("users", n)

    def etl_students(self):
        n = 0
        for r in self.rows("SELECT * FROM students"):
            Student.objects.update_or_create(
                student_id=r.get("student_id"),
                defaults={
                    "student_name": r.get("student_name") or "",
                    "gender": r.get("gender") or "",
                    "address": r.get("address") or "",
                    "contact": r.get("contact") or "",
                    "type": r.get("type") or 0,
                    "passcode": r.get("passcode") or "",
                    "department": self.id_maps.get("dept", {}).get(r.get("dept")),
                    "course": self.id_maps.get("course", {}).get(r.get("course")),
                    "year_level": r.get("year_level") or 1,
                    "active": self._truthy(r.get("active", 1)),
                    "image": (r.get("image") or "").replace("img/", "") or None,
                },
            )
            n += 1
        self.report("students", n)

    def etl_faculty(self):
        n = 0
        for r in self.rows("SELECT * FROM faculty"):
            Faculty.objects.update_or_create(
                faculty_no=r.get("faculty_no"),
                defaults={
                    "faculty_name": r.get("faculty_name") or "",
                    "department": self.id_maps.get("dept", {}).get(r.get("dept")),
                    "passcode": r.get("passcode") or "",
                    "contact": r.get("contacs") or r.get("contact") or "",  # legacy typo
                    "active": self._truthy(r.get("active", 1)),
                },
            )
            n += 1
        self.report("faculty", n)

    def etl_books(self):
        n = 0
        authors = self.id_maps.get("author", {})
        for r in self.rows("SELECT * FROM book"):
            book, _ = Book.objects.update_or_create(
                book_no=r.get("book_no"),
                defaults={
                    "book_title": r.get("book_title") or "",
                    "category": self.id_maps.get("catalogue", {}).get(r.get("category_id")),
                    "publisher": self.id_maps.get("publisher", {}).get(r.get("book_pub")),
                    "library": self.id_maps.get("library", {}).get(r.get("department")),
                    "book_copies": r.get("book_copies") or 1,
                    "isbn": r.get("isbn") or "",
                    "copyright_year": str(r.get("copyright_year") or ""),
                    "date_receive": r.get("date_receive") or None,
                    "location": r.get("location") or "",
                    "image": (r.get("img") or "").replace("images/", "") or None,
                    "status": r.get("status") or Book.Status.NEW,
                },
            )
            # Legacy `author` is a comma-separated list of authors.id values.
            raw = str(r.get("author") or "")
            ids = [int(x) for x in raw.replace(" ", "").split(",") if x.isdigit()]
            linked = [authors[i] for i in ids if i in authors]
            if linked:
                book.authors.set(linked)
            n += 1
        self.report("books", n)

    def etl_borrowings(self):
        # Legacy `borrow_book` has one row per book with a repeated `borrow_no`;
        # `borrow_details` holds the member + lifecycle per `borrow_no`.
        details = {d.get("borrow_no"): d for d in self.rows("SELECT * FROM borrow_details")}
        books_by_no = {b.book_no: b for b in Book.objects.all()}
        headers = {}
        items = 0
        for r in self.rows("SELECT * FROM borrow_book"):
            bno = r.get("borrow_no")
            if bno not in headers:
                det = details.get(bno, {})
                activity = (det.get("activity") or "borrowed").lower()
                if activity not in Borrowing.Activity.values:
                    activity = Borrowing.Activity.BORROWED
                headers[bno], _ = Borrowing.objects.update_or_create(
                    borrow_no=bno,
                    defaults={
                        "member_id": det.get("member_id") or "",
                        "on_date": r.get("on_date"),
                        "due_date": r.get("due_date"),
                        "returned": self._truthy(r.get("ret", 0)),
                        "activity": activity,
                    },
                )
            book = books_by_no.get(r.get("book_no"))
            if book:
                BorrowItem.objects.get_or_create(
                    borrowing=headers[bno], book=book,
                    defaults={"copies": r.get("copies") or 1},
                )
                items += 1
        self.report("borrowings", len(headers))
        self.report("borrow items", items)

    def etl_book_requests(self):
        n = 0
        for r in self.rows("SELECT * FROM book_request"):
            BookRequest.objects.update_or_create(
                request_no=r.get("request_no") or f"R{r.get('request_id')}",
                defaults={
                    "book_title": r.get("book_title") or "",
                    "author": r.get("author") or "",
                    "copies": r.get("copies") or 1,
                    "status": r.get("status") or 0,
                    "requested_by": str(r.get("user_id") or r.get("faculty_id") or ""),
                },
            )
            n += 1
        self.report("book_requests", n)

    def etl_announcements(self):
        n = 0
        users_by_id = {u.id: u for u in User.objects.all()}
        for r in self.rows("SELECT * FROM announcements"):
            Announcement.objects.update_or_create(
                id=r.get("id"),
                defaults={
                    "title": r.get("title") or "",
                    "content": r.get("content") or "",
                    "image": (r.get("img") or "").replace("images/", "") or None,
                    "status": r.get("status") or 0,
                    "posted_by": users_by_id.get(r.get("posted_by")),
                },
            )
            n += 1
        self.report("announcements", n)

    def etl_feedback(self):
        n = 0
        for r in self.rows("SELECT * FROM feedback"):
            Feedback.objects.update_or_create(
                id=r.get("id"),
                defaults={
                    "subject": r.get("subject") or "",
                    "body": r.get("body") or "",
                    "student_id": str(r.get("student_id") or ""),
                },
            )
            n += 1
        self.report("feedback", n)

    def etl_notifications(self):
        n = 0
        for r in self.rows("SELECT * FROM notification"):
            Notification.objects.update_or_create(
                id=r.get("notif_id"),
                defaults={
                    "kind": r.get("notif_id_type") or 1,
                    "notif_type": r.get("notif_type") or "",
                    "subject": r.get("notif_subject") or "",
                    "text": r.get("notif_text") or "",
                    "seen": self._truthy(r.get("notif_status", 0)),
                },
            )
            n += 1
        self.report("notifications", n)

    def etl_logs(self):
        n = 0
        # Bulk insert; logs are append-only and have no stable natural key.
        if ActivityLog.objects.exists():
            self.report("logs (already present, skipped)", ActivityLog.objects.count())
            return
        batch = []
        for r in self.rows("SELECT * FROM logs"):
            batch.append(ActivityLog(
                member_no=str(r.get("student_no") or ""),
                description=r.get("description") or "",
            ))
            n += 1
        ActivityLog.objects.bulk_create(batch, batch_size=500)
        self.report("logs", n)

    def etl_message_templates(self):
        n = 0
        for r in self.rows("SELECT * FROM message_board"):
            MessageTemplate.objects.update_or_create(
                doc_id=r.get("doc_id"),
                defaults={"header": r.get("header") or "", "footer": r.get("footer") or ""},
            )
            n += 1
        self.report("message_templates", n)
