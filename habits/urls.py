from django.urls import path

from habits.views import (
    HabitListCreateAPIView,
    HabitRetrieveUpdateDestroyAPIView,
    PublicHabitListAPIView,
)

urlpatterns = [
    path("", HabitListCreateAPIView.as_view(), name="habit-list"),
    path(
        "public/",
        PublicHabitListAPIView.as_view(),
        name="public-habit-list",
    ),
    path(
        "<int:pk>/",
        HabitRetrieveUpdateDestroyAPIView.as_view(),
        name="habit-detail",
    ),
]
