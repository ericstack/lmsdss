import django_filters as df

from .models import BookRequest, Borrowing


class BorrowingFilter(df.FilterSet):
    """Date-range filtering for issue/return reports (legacy BookIssueReport)."""

    from_date = df.DateFilter(field_name="on_date", lookup_expr="gte")
    to_date = df.DateFilter(field_name="on_date", lookup_expr="lte")

    class Meta:
        model = Borrowing
        fields = ["returned", "activity", "member_id", "from_date", "to_date"]


class BookRequestFilter(df.FilterSet):
    """Date-range filtering for the request report (legacy BookRequestReport)."""

    from_date = df.DateFilter(field_name="date_requested", lookup_expr="gte")
    to_date = df.DateFilter(field_name="date_requested", lookup_expr="lte")

    class Meta:
        model = BookRequest
        fields = ["status", "from_date", "to_date"]
