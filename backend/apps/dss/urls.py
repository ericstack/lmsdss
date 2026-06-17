from django.urls import path

from .views import AcquisitionRecommendations, DashboardSummary, PopularBooks

urlpatterns = [
    path("summary/", DashboardSummary.as_view(), name="dss-summary"),
    path("popular-books/", PopularBooks.as_view(), name="dss-popular"),
    path("recommendations/", AcquisitionRecommendations.as_view(), name="dss-recommendations"),
]
