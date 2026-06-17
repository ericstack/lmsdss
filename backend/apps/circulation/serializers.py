from django.db import transaction
from rest_framework import serializers

from apps.catalog.models import Book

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


class IssueItemSerializer(serializers.Serializer):
    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all())
    copies = serializers.IntegerField(min_value=1, default=1)


class IssueSerializer(serializers.ModelSerializer):
    """Writable nested create for issuing one or more books in a single request
    (replaces the legacy `addIssueBook` action). Validates that each title has
    enough available copies, then creates the Borrowing header + BorrowItem lines
    atomically. `borrow_no` is auto-assigned when not supplied."""

    items = IssueItemSerializer(many=True, write_only=True)

    class Meta:
        model = Borrowing
        fields = ["id", "borrow_no", "member_id", "on_date", "due_date", "activity", "items"]
        extra_kwargs = {"borrow_no": {"required": False}}

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("At least one book is required.")
        merged = {}
        for it in items:
            merged[it["book"]] = merged.get(it["book"], 0) + it["copies"]
        for book, requested in merged.items():
            if requested > book.copies_available:
                raise serializers.ValidationError(
                    f"'{book.book_title}' has {book.copies_available} available "
                    f"copy(ies); {requested} requested."
                )
        return items

    @transaction.atomic
    def create(self, validated_data):
        items = validated_data.pop("items")
        borrow_no = validated_data.pop("borrow_no", None)
        borrowing = Borrowing.objects.create(borrow_no=borrow_no or "", **validated_data)
        if not borrow_no:
            borrowing.borrow_no = f"BR{borrowing.pk:06d}"
            borrowing.save(update_fields=["borrow_no"])
        BorrowItem.objects.bulk_create([
            BorrowItem(borrowing=borrowing, book=it["book"], copies=it["copies"])
            for it in items
        ])
        return borrowing

    def to_representation(self, instance):
        return BorrowingSerializer(instance, context=self.context).data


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
