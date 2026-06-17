from django.contrib import admin

from .models import Author, Book, Catalogue, Library, Publisher

admin.site.register([Author, Publisher, Catalogue, Library, Book])
