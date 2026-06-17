from django.contrib import admin

from .models import Course, Department, Faculty, Student, User

admin.site.register([Department, Course, User, Student, Faculty])
