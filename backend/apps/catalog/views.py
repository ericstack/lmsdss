from rest_framework import viewsets

from .models import Author, Book, Catalogue, Publisher
from .serializers import (
    AuthorSerializer,
    BookSerializer,
    CatalogueSerializer,
    PublisherSerializer,
)


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.select_related("category", "publisher", "library").prefetch_related("authors")
    serializer_class = BookSerializer
    search_fields = ["book_no", "book_title", "isbn"]
    filterset_fields = ["status", "category", "publisher", "library"]


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    search_fields = ["author_name"]


class PublisherViewSet(viewsets.ModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer
    search_fields = ["publisher_name"]


class CatalogueViewSet(viewsets.ModelViewSet):
    queryset = Catalogue.objects.all()
    serializer_class = CatalogueSerializer
    search_fields = ["name", "catalogue_no"]
