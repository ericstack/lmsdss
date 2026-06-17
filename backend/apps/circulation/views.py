from datetime import date

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .filters import BookRequestFilter, BorrowingFilter
from .models import ActivityLog, BookRequest, Borrowing
from .serializers import (
    ActivityLogSerializer,
    BookRequestSerializer,
    BorrowingSerializer,
    IssueSerializer,
)


class BorrowBookViewSet(viewsets.ModelViewSet):
    queryset = Borrowing.objects.prefetch_related("items__book")
    serializer_class = BorrowingSerializer
    search_fields = ["=id", "borrow_no", "member_id"]
    filterset_class = BorrowingFilter

    def get_serializer_class(self):
        # Issuing books is a nested write (header + line items + availability check).
        if self.action == "create":
            return IssueSerializer
        return BorrowingSerializer

    def get_queryset(self):
        # Members (faculty/student) only ever see their own borrowings.
        qs = super().get_queryset()
        user = self.request.user
        if getattr(user, "access", 0) >= 4:  # FACULTY/STUDENT
            return qs.filter(member_id=user.username)
        return qs

    @action(detail=False, methods=["post"])
    def reserve(self, request):
        """Reserve books for a member (legacy Book_Reserve). Same nested payload as
        issuing, but the borrowing is created with activity=reserved. Cancel a
        reservation with DELETE /api/borrowings/{id}/."""
        data = {**request.data, "activity": Borrowing.Activity.RESERVED}
        serializer = IssueSerializer(data=data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def return_book(self, request, pk=None):
        borrowing = self.get_object()
        if borrowing.returned:
            return Response({"detail": "Already returned."}, status=status.HTTP_400_BAD_REQUEST)
        borrowing.returned = True
        borrowing.return_date = date.today()
        borrowing.activity = Borrowing.Activity.RETURNED
        borrowing.save(update_fields=["returned", "return_date", "activity"])
        return Response(BorrowingSerializer(borrowing, context={"request": request}).data)


class BookRequestViewSet(viewsets.ModelViewSet):
    queryset = BookRequest.objects.all()
    serializer_class = BookRequestSerializer
    search_fields = ["=id", "book_title", "author", "request_no"]
    filterset_class = BookRequestFilter


class ActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ActivityLog.objects.all()
    serializer_class = ActivityLogSerializer
    search_fields = ["=id", "member_no", "description"]
