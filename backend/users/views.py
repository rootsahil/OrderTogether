# users/views.py
from rest_framework import generics, permissions
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
import json
from rest_framework.permissions import AllowAny
from .models import Profile
from django.utils.decorators import method_decorator


# CORRECTED: Only import models and serializers relevant to the 'users' app
from .models import Profile
from .serializers import ProfileSerializer, ProfilePictureUpdateSerializer

from rest_framework import generics, views, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from kitchens.models import Kitchen, KitchenInvitation
from kitchens.serializers import KitchenSerializer, KitchenInvitationSerializer, SimpleUserSerializer
from kitchens.permissions import IsKitchenAdmin, IsKitchenMember

User = get_user_model()

# --- Authentication Views ---

@ensure_csrf_cookie
def get_csrf_token_view(request):
    return JsonResponse({'detail': 'CSRF cookie set', 'csrfToken': get_token(request)})

class LoginView(views.APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(request, username=username, password=password)
        if user and hasattr(user, 'profile'):
            login(request, user)
            return Response({
                'message': 'Login successful',
                'user': {'id': user.id, 'username': user.username, 'email': user.email, 'role': user.profile.role}
            })
        return Response({'error': 'Invalid credentials or user profile is missing.'}, status=status.HTTP_401_UNAUTHORIZED)

class LogoutView(views.APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        logout(request)
        return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)


@ensure_csrf_cookie
def check_auth_status_view(request):
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        return JsonResponse({
            'isAuthenticated': True,
            'user': {'id': request.user.id, 'username': request.user.username, 'email': request.user.email, 'role': request.user.profile.role},
            'csrfToken': get_token(request)
        })
    return JsonResponse({'isAuthenticated': False, 'csrfToken': get_token(request)})

# ... other imports
from .models import Profile # Make sure Profile is imported

# ... inside your RegisterView class ...
class RegisterView(views.APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        try:
            data = request.data
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            role_from_frontend = data.get('role') # Get role from frontend

            if not all([username, email, password, role_from_frontend]):
                return Response({'error': 'All fields are required.'}, status=status.HTTP_400_BAD_REQUEST)
            
            # --- FIX: Map frontend role to database role ---
            if role_from_frontend == 'KITCHEN_ADMIN':
                db_role = Profile.Role.KITCHEN_ADMIN  # This correctly resolves to 'ADMIN'
            elif role_from_frontend == 'STUDENT': # Assuming 'STUDENT' from your form maps to MEMBER
                db_role = Profile.Role.KITCHEN_MEMBER # This correctly resolves to 'MEMBER'
            else:
                return Response({'error': 'Invalid role specified.'}, status=status.HTTP_400_BAD_REQUEST)
            # --- END FIX ---

            if User.objects.filter(username=username).exists():
                return Response({'error': 'A user with this username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

            user = User.objects.create_user(username=username, email=email, password=password)
            
            # Use the corrected database role value
            user.profile.role = db_role
            user.profile.save()

            login(request, user)
            
            return Response({
                'message': 'Registration successful.',
                'user': {'id': user.id, 'username': user.username, 'email': user.email, 'role': user.profile.role}
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({'error': f'An error occurred: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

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

@method_decorator(ensure_csrf_cookie, name='dispatch')
class UserView(generics.RetrieveAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = SimpleUserSerializer

    def get_object(self):
        return self.request.user