from django.contrib import admin

from .models import Announcement, Feedback, MessageTemplate, Notification

admin.site.register([Announcement, Feedback, Notification, MessageTemplate])
