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
