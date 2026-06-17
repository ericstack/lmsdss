from rest_framework import serializers

from .models import ActivityLog, BookRequest, Borrowing, BorrowItem, OverDue


class BorrowItemSerializer(serializers.ModelSerializer):
    book_no = serializers.CharField(source="book.book_no", read_only=True)
    book_title = serializers.CharField(source="book.book_title", read_only=True)

    class Meta:
        model = BorrowItem
        fields = ["id", "book", "book_no", "book_title", "copies"]


class BorrowingSerializer(serializers.ModelSerializer):
    items = BorrowItemSerializer(many=True, read_only=True)
    activity_label = serializers.CharField(source="get_activity_display", read_only=True)

    class Meta:
        model = Borrowing
        fields = "__all__"


class BookRequestSerializer(serializers.ModelSerializer):
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = BookRequest
        fields = "__all__"


class OverDueSerializer(serializers.ModelSerializer):
    class Meta:
        model = OverDue
        fields = "__all__"


class ActivityLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityLog
        fields = "__all__"
