from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.catalog import views as catalog_views
from apps.circulation import views as circ_views
from apps.engagement import views as eng_views
from apps.members import views as member_views

router = DefaultRouter()
# members
router.register("users", member_views.UserViewSet)
router.register("students", member_views.StudentViewSet)
router.register("faculty", member_views.FacultyViewSet)
router.register("departments", member_views.DepartmentViewSet)
router.register("courses", member_views.CourseViewSet)
# catalog
router.register("books", catalog_views.BookViewSet)
router.register("authors", catalog_views.AuthorViewSet)
router.register("publishers", catalog_views.PublisherViewSet)
router.register("catalogues", catalog_views.CatalogueViewSet)
# circulation
router.register("borrowings", circ_views.BorrowBookViewSet)
router.register("book-requests", circ_views.BookRequestViewSet)
router.register("logs", circ_views.ActivityLogViewSet)
# engagement
router.register("announcements", eng_views.AnnouncementViewSet)
router.register("feedback", eng_views.FeedbackViewSet)
router.register("notifications", eng_views.NotificationViewSet)
router.register("message-templates", eng_views.MessageTemplateViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/auth/me/", member_views.MeView.as_view(), name="me"),
    path("api/", include(router.urls)),
    path("api/settings/maintenance/", eng_views.MaintenanceSettingView.as_view(), name="maintenance"),
    path("api/dss/", include("apps.dss.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
