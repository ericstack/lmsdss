from rest_framework import viewsets

from .models import Course, Department, Faculty, Student, User
from .serializers import (
    CourseSerializer,
    DepartmentSerializer,
    FacultySerializer,
    StudentSerializer,
    UserSerializer,
)


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    search_fields = ["=id", "department_name", "department_code"]


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related("department").all()
    serializer_class = CourseSerializer
    search_fields = ["=id", "course_name", "course_code"]


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related("department").all()
    serializer_class = UserSerializer
    search_fields = ["=id", "username"]
    filterset_fields = ["access", "active"]


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.select_related("department", "course").all()
    serializer_class = StudentSerializer
    search_fields = ["=id", "student_id", "student_name"]
    filterset_fields = ["active", "type", "department", "course"]


class FacultyViewSet(viewsets.ModelViewSet):
    queryset = Faculty.objects.select_related("department").all()
    serializer_class = FacultySerializer
    search_fields = ["=id", "faculty_no", "faculty_name"]
    filterset_fields = ["active", "department"]
