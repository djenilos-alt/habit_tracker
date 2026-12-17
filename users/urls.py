from django.urls import path
from rest_framework_simplejwt.views import TokenVerifyView

from users.views import (
    CustomTokenObtainPairView,
    CustomTokenRefreshView,
    UserProfileView,
    UserRegistrationView,
)

urlpatterns = [
    path("register/", UserRegistrationView.as_view(), name="register"),
    path("login/", CustomTokenObtainPairView.as_view(), name="login"),
    path(
        "token/refresh/",
        CustomTokenRefreshView.as_view(),
        name="token_refresh",
    ),
    path("token/verify/", TokenVerifyView.as_view(), name="token_verify"),
    path("profile/", UserProfileView.as_view(), name="profile"),
]
