import django_filters as df
from rest_framework import viewsets

from .models import Author, Book, Catalogue, Publisher
from .serializers import (
    AuthorSerializer,
    BookSerializer,
    CatalogueSerializer,
    PublisherSerializer,
)


class BookFilter(df.FilterSet):
    """Status + date-received range filtering (legacy bookReport)."""

    from_date = df.DateFilter(field_name="date_receive", lookup_expr="gte")
    to_date = df.DateFilter(field_name="date_receive", lookup_expr="lte")

    class Meta:
        model = Book
        fields = ["status", "category", "publisher", "library", "from_date", "to_date"]


class BookViewSet(viewsets.ModelViewSet):
    # distinct() because searching authors__author_name can join multiple author
    # rows per book and would otherwise return duplicates.
    queryset = (
        Book.objects.select_related("category", "publisher", "library")
        .prefetch_related("authors").distinct()
    )
    serializer_class = BookSerializer
    search_fields = ["=id", "book_no", "book_title", "isbn", "authors__author_name"]
    filterset_class = BookFilter


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    search_fields = ["=id", "author_name"]


class PublisherViewSet(viewsets.ModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer
    search_fields = ["=id", "publisher_name"]


class CatalogueViewSet(viewsets.ModelViewSet):
    queryset = Catalogue.objects.all()
    serializer_class = CatalogueSerializer
    search_fields = ["=id", "name", "catalogue_no"]
