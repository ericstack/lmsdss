from django.db import models


class Author(models.Model):
    author_name = models.CharField(max_length=150)

    class Meta:
        ordering = ["author_name"]

    def __str__(self):
        return self.author_name


class Publisher(models.Model):
    publisher_name = models.CharField(max_length=150)

    class Meta:
        ordering = ["publisher_name"]

    def __str__(self):
        return self.publisher_name


class Catalogue(models.Model):
    """Book category / classification (legacy `catalogue` table)."""

    catalogue_no = models.CharField(max_length=50, blank=True)
    name = models.CharField(max_length=150)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Library(models.Model):
    """Physical library/branch (legacy `libraries` table)."""

    library_name = models.CharField(max_length=150)

    class Meta:
        verbose_name_plural = "Libraries"

    def __str__(self):
        return self.library_name


class Book(models.Model):
    class Status(models.IntegerChoices):
        NEW = 1, "New"
        ARCHIVE = 2, "Archive"
        DAMAGED = 3, "Damaged"
        LOST = 4, "Lost"
        OLD = 5, "Old"

    book_no = models.CharField(max_length=50, unique=True)
    book_title = models.CharField(max_length=255)
    category = models.ForeignKey(Catalogue, on_delete=models.SET_NULL, null=True, related_name="books")
    authors = models.ManyToManyField(Author, related_name="books", blank=True)
    publisher = models.ForeignKey(Publisher, on_delete=models.SET_NULL, null=True, related_name="books")
    library = models.ForeignKey(Library, on_delete=models.SET_NULL, null=True, related_name="books")
    book_copies = models.PositiveIntegerField(default=1)
    isbn = models.CharField(max_length=30, blank=True)
    copyright_year = models.CharField(max_length=10, blank=True)
    date_receive = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=100, blank=True)
    image = models.ImageField(upload_to="books/", blank=True, null=True)
    status = models.IntegerField(choices=Status.choices, default=Status.NEW)

    class Meta:
        ordering = ["book_title"]

    def __str__(self):
        return f"{self.book_no} - {self.book_title}"

    @property
    def copies_available(self):
        # Copies currently out = sum of line items on borrowings not yet returned.
        out = (
            self.borrow_items.filter(borrowing__returned=False)
            .aggregate(n=models.Sum("copies"))["n"]
            or 0
        )
        return max(self.book_copies - out, 0)
