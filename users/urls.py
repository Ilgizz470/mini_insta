from django.urls import path
from .views import MyProfileAPI, RegisterAPI, LoginAPI, UserProfileAPI, FollowToggleView

urlpatterns = [
    path("me/", MyProfileAPI.as_view(), name="my-profile"),
    path("register/", RegisterAPI.as_view(), name="register"),
    path("login/", LoginAPI.as_view(), name="login"),
    path("<str:username>/", UserProfileAPI.as_view(), name="user-profile"),
    path("<str:username>/follow/", FollowToggleView.as_view(), name="follow-toggle"),
]
