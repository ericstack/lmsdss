from django.db import models

from apps.members.models import User


class Announcement(models.Model):
    class Status(models.IntegerChoices):
        PENDING = 0, "Pending"
        APPROVED = 1, "Approved"

    title = models.CharField(max_length=200)
    content = models.TextField(blank=True)
    image = models.ImageField(upload_to="announcements/", blank=True, null=True)
    date = models.DateTimeField(auto_now_add=True)
    status = models.IntegerField(choices=Status.choices, default=Status.PENDING)
    posted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="announcements")

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return self.title


class Feedback(models.Model):
    subject = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    student_id = models.CharField(max_length=50, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return self.subject


class Notification(models.Model):
    class Kind(models.IntegerChoices):
        REQUEST = 1, "Request"
        FEEDBACK = 2, "Feedback"

    kind = models.IntegerField(choices=Kind.choices)
    notif_type = models.CharField(max_length=50, blank=True)
    subject = models.CharField(max_length=200, blank=True)
    text = models.TextField(blank=True)
    seen = models.BooleanField(default=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name="notifications")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]


class MessageTemplate(models.Model):
    """SMS/notice templates (legacy `message_board`)."""

    doc_id = models.CharField(max_length=30, unique=True)
    header = models.TextField(blank=True)
    footer = models.TextField(blank=True)

    def __str__(self):
        return self.doc_id


class MaintenanceSetting(models.Model):
    """Singleton circulation policy config (legacy `maintenace` table, pri_id=1)."""

    loan_days = models.PositiveSmallIntegerField(default=7, help_text="Borrowing period (legacy men_1)")
    penalty_per_day = models.DecimalField(max_digits=8, decimal_places=2, default=0, help_text="legacy men_2")
    max_books = models.PositiveSmallIntegerField(default=3, help_text="Max books per borrow (legacy men_3)")

    def __str__(self):
        return f"Policy: {self.loan_days}d, ₱{self.penalty_per_day}/day, max {self.max_books}"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def save(self, *args, **kwargs):
        self.pk = 1  # enforce singleton
        super().save(*args, **kwargs)
