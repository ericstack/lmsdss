"""Decision Support System endpoints.

These read-only endpoints turn the circulation history into the analytics the
README promised but the legacy PHP app never actually built: usage trends,
acquisition recommendations, and simple demand forecasting.
"""
from datetime import date, timedelta

from django.db.models import Count
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.models import Book
from apps.circulation.models import BookRequest, BorrowItem, Borrowing


class DashboardSummary(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = date.today()
        return Response({
            "total_books": Book.objects.count(),
            "total_copies": sum(Book.objects.values_list("book_copies", flat=True)),
            "active_borrowings": Borrowing.objects.filter(returned=False).count(),
            "overdue": Borrowing.objects.filter(returned=False, due_date__lt=today).count(),
            "pending_requests": BookRequest.objects.filter(status=BookRequest.Status.PENDING).count(),
        })


class PopularBooks(APIView):
    """Most-borrowed titles over a trailing window (usage trends)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        days = int(request.query_params.get("days", 90))
        since = date.today() - timedelta(days=days)
        rows = (
            BorrowItem.objects.filter(borrowing__on_date__gte=since)
            .values("book__book_no", "book__book_title")
            .annotate(times_borrowed=Count("id"))
            .order_by("-times_borrowed")[:20]
        )
        return Response(list(rows))


class BorrowingTrend(APIView):
    """Borrowings per day over a trailing window, gap-filled to a continuous series."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        days = int(request.query_params.get("days", 30))
        start = date.today() - timedelta(days=days - 1)
        counts = dict(
            BorrowItem.objects.filter(borrowing__on_date__gte=start)
            .values_list("borrowing__on_date")
            .annotate(n=Count("id"))
            .values_list("borrowing__on_date", "n")
        )
        series = [
            {"date": (start + timedelta(days=i)).isoformat(),
             "count": counts.get(start + timedelta(days=i), 0)}
            for i in range(days)
        ]
        return Response(series)


class CategoryDistribution(APIView):
    """How many titles sit in each catalogue/category (collection makeup)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        rows = (
            Book.objects.values("category__name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )
        return Response([
            {"category": r["category__name"] or "Uncategorized", "count": r["count"]}
            for r in rows
        ])


class AcquisitionRecommendations(APIView):
    """Recommend titles to acquire: high demand vs. low available stock."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        since = date.today() - timedelta(days=180)
        demand = (
            BorrowItem.objects.filter(borrowing__on_date__gte=since)
            .values("book_id", "book__book_no", "book__book_title", "book__book_copies")
            .annotate(demand=Count("id"))
            .order_by("-demand")
        )
        recs = []
        for row in demand:
            copies = row["book__book_copies"] or 1
            ratio = row["demand"] / copies
            if ratio >= 3:  # borrowed 3x+ per owned copy in the window
                recs.append({
                    "book_no": row["book__book_no"],
                    "book_title": row["book__book_title"],
                    "copies_owned": copies,
                    "demand": row["demand"],
                    "demand_per_copy": round(ratio, 2),
                    "suggested_additional_copies": max(1, round(ratio) - copies),
                })
        return Response(recs[:25])
