from django.urls import path
from .views import (
    UserRegistrationView,
    UserLoginView,
    UserLogoutView,
    MyProfileDetailView,
    ProfilePictureUploadView,
    get_csrf_token_view,
    check_auth_status_view,
)
from group_carts.views import UserByNameAPI

urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('login/', UserLoginView.as_view(), name='user-login'),
    path('logout/', UserLogoutView.as_view(), name='user-logout'),
    
    path('profile/', MyProfileDetailView.as_view(), name='my-profile-detail'),
    path('profile/upload-picture/', ProfilePictureUploadView.as_view(), name='profile-picture-upload'),

    path('get-csrf-token/', get_csrf_token_view, name='get-csrf-token'),
    
    path('check-status/', check_auth_status_view, name='check-status'),
]
