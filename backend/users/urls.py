# users/urls.py
from django.urls import path
# We will create the views file in the next step
from . import views

app_name = 'users'

urlpatterns = [
    path('get-csrf-token/', views.get_csrf_token_view, name='get-csrf-token'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('check-status/', views.check_auth_status_view, name='check-status'),
    path('register/', views.register_view, name='register'),

    # NEW: Add a URL for getting profile details
    path('profile/', views.MyProfileDetailView.as_view(), name='my-profile-detail'),
    # NEW: Add a URL for uploading a new picture
    path('profile/upload-picture/', views.ProfilePictureUploadView.as_view(), name='profile-picture-upload'),
]