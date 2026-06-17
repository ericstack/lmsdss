from django.contrib import admin

from .models import ActivityLog, BookRequest, Borrowing, BorrowItem, OverDue

admin.site.register([Borrowing, BorrowItem, BookRequest, OverDue, ActivityLog])
