"""Auto-create staff notifications when members submit requests or feedback.

Replaces the inline `INSERT INTO notification` the legacy `addRequest` and
`addFeedBack` handlers did. Wired up in EngagementConfig.ready().
"""
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.circulation.models import BookRequest

from .models import Feedback, Notification


@receiver(post_save, sender=BookRequest)
def notify_on_request(sender, instance, created, **kwargs):
    if not created:
        return
    Notification.objects.create(
        kind=Notification.Kind.REQUEST,
        notif_type="book_request",
        subject="New book request",
        text=f"{instance.book_title} (x{instance.copies}) requested.",
    )


@receiver(post_save, sender=Feedback)
def notify_on_feedback(sender, instance, created, **kwargs):
    if not created:
        return
    Notification.objects.create(
        kind=Notification.Kind.FEEDBACK,
        notif_type="feedback",
        subject="New feedback",
        text=instance.subject,
    )
