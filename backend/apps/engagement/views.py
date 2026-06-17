from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Announcement, Feedback, MaintenanceSetting, MessageTemplate, Notification
from .serializers import (
    AnnouncementSerializer,
    FeedbackSerializer,
    MaintenanceSettingSerializer,
    MessageTemplateSerializer,
    NotificationSerializer,
)


class AnnouncementViewSet(viewsets.ModelViewSet):
    queryset = Announcement.objects.select_related("posted_by").all()
    serializer_class = AnnouncementSerializer
    search_fields = ["=id", "title", "content"]
    filterset_fields = ["status"]


class FeedbackViewSet(viewsets.ModelViewSet):
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer
    search_fields = ["=id", "subject", "body", "student_id"]


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    search_fields = ["=id", "subject", "text"]
    filterset_fields = ["kind", "seen"]


class MessageTemplateViewSet(viewsets.ModelViewSet):
    queryset = MessageTemplate.objects.all()
    serializer_class = MessageTemplateSerializer
    search_fields = ["=id", "doc_id"]
    lookup_field = "doc_id"


class MaintenanceSettingView(APIView):
    """Read/update the singleton circulation policy (legacy Maintenance/Maintenace_Edit)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(MaintenanceSettingSerializer(MaintenanceSetting.load()).data)

    def put(self, request):
        serializer = MaintenanceSettingSerializer(MaintenanceSetting.load(), data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
