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
    `is_member` is true for faculty/student accounts (access >= FACULTY).

    PATCH lets a user update their own username and/or password. Changes require
    the current password. When a member renames, their borrowings' member_id is
    updated in step so their borrowing history stays linked."""

    permission_classes = [IsAuthenticated]

    @staticmethod
    def _payload(u):
        return {
            "id": u.id,
            "username": u.username,
            "access": u.access,
            "access_label": u.get_access_display(),
            "is_member": u.access >= User.Access.FACULTY,
        }

    def get(self, request):
        return Response(self._payload(request.user))

    def patch(self, request):
        from django.db import transaction

        from apps.circulation.models import Borrowing

        user = request.user
        new_username = (request.data.get("username") or "").strip()
        new_password = request.data.get("new_password") or ""
        current_password = request.data.get("current_password") or ""

        if not new_username and not new_password:
            return Response({"detail": "Nothing to update."}, status=400)
        if not user.check_password(current_password):
            return Response({"current_password": "Current password is incorrect."}, status=400)

        old_username = user.username
        with transaction.atomic():
            if new_username and new_username != old_username:
                if User.objects.exclude(pk=user.pk).filter(username=new_username).exists():
                    return Response({"username": "That username is already taken."}, status=400)
                user.username = new_username
                if user.access >= User.Access.FACULTY:
                    Borrowing.objects.filter(member_id=old_username).update(member_id=new_username)
            if new_password:
                user.set_password(new_password)
            user.save()

        return Response(self._payload(user))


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
