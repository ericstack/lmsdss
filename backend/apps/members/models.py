from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class Department(models.Model):
    department_name = models.CharField(max_length=150)
    department_code = models.CharField(max_length=20, unique=True)

    class Meta:
        ordering = ["department_name"]

    def __str__(self):
        return self.department_name


class Course(models.Model):
    course_name = models.CharField(max_length=150)
    course_code = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True,
        to_field="department_code", db_column="department_code", related_name="courses",
    )
    num_year = models.PositiveSmallIntegerField(default=4)

    class Meta:
        ordering = ["course_name"]

    def __str__(self):
        return self.course_name


class UserManager(BaseUserManager):
    def create_user(self, username, password=None, **extra):
        if not username:
            raise ValueError("Username is required")
        user = self.model(username=username, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra):
        extra.setdefault("access", User.Access.ADMIN)
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self.create_user(username, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    """Staff/admin/librarian accounts (replaces legacy `users` table)."""

    class Access(models.IntegerChoices):
        ADMIN = 0, "Admin"
        CHIEF_LIBRARIAN = 1, "Chief Librarian"
        ASST_LIBRARIAN = 2, "Assistant Librarian"
        STAFF = 3, "Library Staff"
        FACULTY = 4, "Faculty"
        STUDENT = 5, "Student"

    username = models.CharField(max_length=100, unique=True)
    access = models.IntegerField(choices=Access.choices, default=Access.STAFF)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="users"
    )
    active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)

    objects = UserManager()
    USERNAME_FIELD = "username"

    class Meta:
        ordering = ["username"]

    @property
    def is_active(self):
        return self.active

    def __str__(self):
        return self.username


class Student(models.Model):
    class Type(models.IntegerChoices):
        NORMAL = 0, "Normal"
        DEAF = 1, "Deaf/Disfigured"
        BLIND = 2, "Blind"

    student_id = models.CharField(max_length=50, unique=True)
    student_name = models.CharField(max_length=150)
    gender = models.CharField(max_length=10, blank=True)
    address = models.CharField(max_length=255, blank=True)
    contact = models.CharField(max_length=30, blank=True)
    type = models.IntegerField(choices=Type.choices, default=Type.NORMAL)
    passcode = models.CharField(max_length=128, blank=True)  # legacy MD5; migrate on login
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name="students")
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, related_name="students")
    year_level = models.PositiveSmallIntegerField(default=1)
    active = models.BooleanField(default=True)
    image = models.ImageField(upload_to="student_images/", blank=True, null=True)

    class Meta:
        ordering = ["student_name"]

    def __str__(self):
        return f"{self.student_id} - {self.student_name}"


class Faculty(models.Model):
    faculty_no = models.CharField(max_length=50, unique=True)
    faculty_name = models.CharField(max_length=150)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name="faculty")
    passcode = models.CharField(max_length=128, blank=True)
    contact = models.CharField(max_length=30, blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Faculty"
        ordering = ["faculty_name"]

    def __str__(self):
        return f"{self.faculty_no} - {self.faculty_name}"
