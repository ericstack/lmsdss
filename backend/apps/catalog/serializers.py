from rest_framework import serializers

from .models import Author, Book, Catalogue, Library, Publisher


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = "__all__"


class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publisher
        fields = "__all__"


class CatalogueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Catalogue
        fields = "__all__"


class LibrarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Library
        fields = "__all__"


class BookSerializer(serializers.ModelSerializer):
    author_names = serializers.StringRelatedField(source="authors", many=True, read_only=True)
    publisher_name = serializers.CharField(source="publisher.publisher_name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    copies_available = serializers.IntegerField(read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Book
        fields = "__all__"
