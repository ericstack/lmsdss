from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Course, Department, Faculty, Student, User
from .serializers import (
    CourseSerializer,
    DepartmentSerializer,
    FacultySerializer,
    StudentSerializer,
    UserSerializer,
)


class MeView(APIView):
    """Identity of the logged-in user, so the SPA can pick the right dashboard.
    `is_member` is true for faculty/student accounts (access >= FACULTY)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        u = request.user
        return Response({
            "id": u.id,
            "username": u.username,
            "access": u.access,
            "access_label": u.get_access_display(),
            "is_member": u.access >= User.Access.FACULTY,
        })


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
