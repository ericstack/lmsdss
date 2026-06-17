from django.db import models

from apps.catalog.models import Book


class Borrowing(models.Model):
    """A borrowing transaction by one member (legacy `borrow_book` + `borrow_details`).

    The legacy schema repeated `borrow_no` across rows (one per book) and kept the
    member/lifecycle in a separate `borrow_details` table. Here the transaction is a
    single header row with `BorrowItem` lines for each book.
    """

    class Activity(models.TextChoices):
        RESERVED = "reserved", "Reserved"
        BORROWED = "borrowed", "Borrowed"
        LIMBO = "limbo", "Limbo"
        OVERDUE = "overdue", "Overdue"
        RETURNED = "returned", "Returned"

    borrow_no = models.CharField(max_length=50, unique=True, db_index=True)
    member_id = models.CharField(max_length=50, db_index=True, help_text="student_id or faculty_no")
    on_date = models.DateField()
    due_date = models.DateField()
    returned = models.BooleanField(default=False)
    return_date = models.DateField(null=True, blank=True)
    activity = models.CharField(max_length=20, choices=Activity.choices, default=Activity.BORROWED)

    class Meta:
        ordering = ["-on_date"]

    def __str__(self):
        return f"{self.borrow_no} -> {self.member_id}"


class BorrowItem(models.Model):
    borrowing = models.ForeignKey(Borrowing, on_delete=models.CASCADE, related_name="items")
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="borrow_items")
    copies = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.borrowing.borrow_no}: {self.book.book_no} x{self.copies}"


class BookRequest(models.Model):
    class Status(models.IntegerChoices):
        PENDING = 0, "Pending"
        APPROVED = 1, "Approved"

    request_no = models.CharField(max_length=50, blank=True)
    book_title = models.CharField(max_length=255)
    author = models.CharField(max_length=150, blank=True)
    copies = models.PositiveIntegerField(default=1)
    date_requested = models.DateField(auto_now_add=True)
    status = models.IntegerField(choices=Status.choices, default=Status.PENDING)
    requested_by = models.CharField(max_length=50, blank=True, help_text="user/faculty identifier")

    class Meta:
        ordering = ["-date_requested", "-id"]

    def __str__(self):
        return self.book_title


class OverDue(models.Model):
    borrowing = models.ForeignKey(Borrowing, on_delete=models.CASCADE, related_name="overdue_notices")
    prev_send = models.DateField(null=True, blank=True)
    next_send = models.DateField(null=True, blank=True)
    sent = models.BooleanField(default=False)


class ActivityLog(models.Model):
    """Login/logout and activity audit trail (legacy `logs`)."""

    member_no = models.CharField(max_length=50, db_index=True)
    description = models.CharField(max_length=100)
    date_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_time"]

    def __str__(self):
        return f"{self.member_no}: {self.description}"
