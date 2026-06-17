from rest_framework import serializers

from .models import (
    Announcement,
    Feedback,
    MaintenanceSetting,
    MessageTemplate,
    Notification,
)


class AnnouncementSerializer(serializers.ModelSerializer):
    posted_by_name = serializers.CharField(source="posted_by.username", read_only=True)

    class Meta:
        model = Announcement
        fields = "__all__"


class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = "__all__"


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = "__all__"


class MessageTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MessageTemplate
        fields = "__all__"


class MaintenanceSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaintenanceSetting
        fields = ["loan_days", "penalty_per_day", "max_books"]
