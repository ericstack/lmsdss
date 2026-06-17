from rest_framework import viewsets

from .models import Announcement, Feedback, Notification
from .serializers import (
    AnnouncementSerializer,
    FeedbackSerializer,
    NotificationSerializer,
)


class AnnouncementViewSet(viewsets.ModelViewSet):
    queryset = Announcement.objects.select_related("posted_by").all()
    serializer_class = AnnouncementSerializer
    search_fields = ["title", "content"]
    filterset_fields = ["status"]


class FeedbackViewSet(viewsets.ModelViewSet):
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer
    search_fields = ["subject", "body", "student_id"]


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    filterset_fields = ["kind", "seen"]
