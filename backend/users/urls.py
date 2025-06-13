# users/urls.py
from django.urls import path
# We will create the views file in the next step
from . import views
from .views import (
    get_csrf_token_view, 
    check_auth_status_view,
    RegisterView, # You already have this
    LoginView,    # <-- ADD THIS
    LogoutView,   # <-- ADD THIS
    MyProfileDetailView,
    ProfilePictureUploadView
)

app_name = 'users'

urlpatterns = [
    path('get-csrf-token/', get_csrf_token_view, name='get-csrf-token'),
    
    # --- CHANGE THIS LINE ---
    path('login/', LoginView.as_view(), name='login'),
    
    # --- AND CHANGE THIS LINE ---
    path('logout/', LogoutView.as_view(), name='logout'),
    
    path('check-status/', check_auth_status_view, name='check-status'),
    path('register/', RegisterView.as_view(), name='register'),

    path('profile/', MyProfileDetailView.as_view(), name='my-profile-detail'),
    path('profile/upload-picture/', ProfilePictureUploadView.as_view(), name='profile-picture-upload'),
]