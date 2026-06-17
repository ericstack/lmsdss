from django.urls import path

from .views import (
    AcquisitionRecommendations,
    BorrowingTrend,
    CategoryDistribution,
    DashboardSummary,
    PopularBooks,
)

urlpatterns = [
    path("summary/", DashboardSummary.as_view(), name="dss-summary"),
    path("popular-books/", PopularBooks.as_view(), name="dss-popular"),
    path("trend/", BorrowingTrend.as_view(), name="dss-trend"),
    path("categories/", CategoryDistribution.as_view(), name="dss-categories"),
    path("recommendations/", AcquisitionRecommendations.as_view(), name="dss-recommendations"),
]
