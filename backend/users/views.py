# users/views.py
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
import json

# CORRECTED: Only import models and serializers relevant to the 'users' app
from .models import Profile
from .serializers import ProfileSerializer, ProfilePictureUpdateSerializer

from rest_framework import generics, views, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from kitchens.models import Kitchen, KitchenInvitation
from kitchens.serializers import KitchenSerializer, KitchenInvitationSerializer
from kitchens.permissions import IsKitchenAdmin, IsKitchenMember

User = get_user_model()

# --- Authentication Views ---

@ensure_csrf_cookie
def get_csrf_token_view(request):
    return JsonResponse({'detail': 'CSRF cookie set', 'csrfToken': get_token(request)})

@require_POST
def login_view(request):
    try:
        data = json.loads(request.body)
        username, password = data.get('username'), data.get('password')
        user = authenticate(request, username=username, password=password)
        if user and hasattr(user, 'profile'):
            login(request, user)
            return JsonResponse({
                'message': 'Login successful',
                'user': {'id': user.id, 'username': user.username, 'email': user.email, 'role': user.profile.role}
            })
        return JsonResponse({'error': 'Invalid credentials or profile missing'}, status=401)
    except Exception:
        return JsonResponse({'error': 'Invalid request'}, status=400)

@require_POST
def logout_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Not logged in'}, status=400)
    logout(request)
    return JsonResponse({'message': 'Logout successful'})

@ensure_csrf_cookie
def check_auth_status_view(request):
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        return JsonResponse({
            'isAuthenticated': True,
            'user': {'id': request.user.id, 'username': request.user.username, 'email': request.user.email, 'role': request.user.profile.role},
            'csrfToken': get_token(request)
        })
    return JsonResponse({'isAuthenticated': False, 'csrfToken': get_token(request)})

@require_POST
def register_view(request):
    try:
        data = json.loads(request.body)
        username, email, password, role = data.get('username'), data.get('email'), data.get('password'), data.get('role')
        if not all([username, email, password, role]):
            return JsonResponse({'error': 'All fields are required.'}, status=400)
        
        # The post_save signal in users/models.py creates the Profile automatically
        user = User.objects.create_user(username=username, email=email, password=password)
        user.profile.role = role
        user.profile.save()

        login(request, user)
        return JsonResponse({
            'message': 'Registration successful.',
            'user': {'id': user.id, 'username': user.username, 'email': user.email, 'role': role}
        }, status=201)
    except Exception as e:
        return JsonResponse({'error': f'An error occurred: {e}'}, status=400)

# --- Profile Views ---
    
class MyProfileDetailView(generics.RetrieveAPIView):
    """
    Gets the profile details for the currently logged-in user.
    """
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user.profile

class ProfilePictureUploadView(generics.UpdateAPIView):
    """
    Handles uploading a new profile picture for the logged-in user.
    """
    queryset = Profile.objects.all()
    serializer_class = ProfilePictureUpdateSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user.profile