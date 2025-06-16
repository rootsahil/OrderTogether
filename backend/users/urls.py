# users/urls.py
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

# We will create the views file in the next step
from .views import (
    get_csrf_token_view,
    check_auth_status_view,
    current_user,
    RegisterView,
    LogoutView,
    MyProfileDetailView,
    ProfilePictureUploadView,
    CookieTokenObtainPairView
)

app_name = 'users'

urlpatterns = [
    path('get-csrf-token/', get_csrf_token_view, name='get-csrf-token'),

    path('check-status/', check_auth_status_view, name='check-status'),
    path('user/', current_user, name='current-user'),

    path('register/', RegisterView.as_view(), name='register'),
    path('login/', TokenObtainPairView.as_view(), name='login'),
    path('login/', CookieTokenObtainPairView.as_view(), name="token_obtain_pair_cookie"),
    path('logout/', LogoutView.as_view(), name='logout'),

    path('refresh/', TokenRefreshView.as_view(), name='refresh'),

    path('profile/', MyProfileDetailView.as_view(), name='my-profile-detail'),
    path('profile/upload-picture/', ProfilePictureUploadView.as_view(), name='profile-picture-upload'),

    # path('login/', LoginView.as_view(), name='login'),
]
