# users/views.py

# Django and DRF Imports
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import generics, views, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

# Local App Imports
from .models import Profile
from .serializers import ProfileSerializer, ProfilePictureUpdateSerializer

# This User model is the standard Django user
User = get_user_model()


# --- Authentication Views ---
@ensure_csrf_cookie
def get_csrf_token_view(request):
    """
    Sets the CSRF cookie on the client and returns the token value.
    """
    return JsonResponse({
        'detail': 'CSRF cookie set',
        'csrfToken': get_token(request)
    })



@ensure_csrf_cookie
def check_auth_status_view(request):
    """
    Checks if a user is authenticated and returns their details.
    """
    print(f"=== AUTH STATUS CHECK ===")
    print(f"Session key: {request.session.session_key}")
    print(f"User: {request.user}")
    print(f"User ID: {getattr(request.user, 'id', 'Anonymous')}")
    print(f"User is authenticated: {request.user.is_authenticated}")
    print(f"User has profile: {hasattr(request.user, 'profile')}")
    print(f"Session data: {dict(request.session.items())}")
    print(f"CSRF token: {get_token(request)}")
    
    if hasattr(request.user, 'profile'):
        print(f"User profile role: {request.user.profile.role}")
    print("========================")
    
    # Log the user details for debugging
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        return JsonResponse({
            'isAuthenticated': True,
            'user': {
                'id': request.user.id,
                'username': request.user.username,
                'email': request.user.email,
                'role': request.user.profile.role,
                'profile_picture_url': request.user.profile.profile_picture_url
            },
            'csrfToken': get_token(request)
        })

    return JsonResponse({
        'isAuthenticated': False,
        'csrfToken': get_token(request)
    })

class LoginView(views.APIView):
    """
    Handles user login.
    """
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(request, username=username, password=password)

        if user and hasattr(user, 'profile'):
            login(request, user)
            print("Login succesful")
            return Response({
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'role': user.profile.role,
                    'profile_picture_url': user.profile.profile_picture_url
                },
                'csrfToken': get_token(request)  # Add this line

            })
        return Response({'error': 'Invalid credentials or user profile is missing.'}, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(views.APIView):
    """
    Handles user logout.
    """
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        logout(request)
        return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)


class RegisterView(views.APIView):
    """
    Handles new user registration.
    """
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        try:
            data = request.data
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            role_from_frontend = data.get('role')

            if not all([username, email, password, role_from_frontend]):
                return Response({'error': 'All fields are required.'}, status=status.HTTP_400_BAD_REQUEST)

            # Map frontend role string to the correct model choice
            if role_from_frontend == 'KITCHEN_ADMIN':
                db_role = Profile.Role.KITCHEN_ADMIN
            elif role_from_frontend == 'STUDENT':
                db_role = Profile.Role.KITCHEN_MEMBER
            else:
                return Response({'error': 'Invalid role specified.'}, status=status.HTTP_400_BAD_REQUEST)

            if User.objects.filter(username=username).exists():
                return Response({'error': 'A user with this username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

            user = User.objects.create_user(
                username=username, email=email, password=password
            )

            # Assign the role to the user's profile
            user.profile.role = db_role
            user.profile.save()

            login(request, user)

            return Response({
                'message': 'Registration successful.',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'role': user.profile.role,
                    'profile_picture_url': user.profile.profile_picture_url
                }
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            # General error handler for unexpected issues
            return Response({'error': f'An error occurred: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)


# --- Profile Management Views ---

class MyProfileDetailView(generics.RetrieveAPIView):
    """
    Gets the profile details for the currently logged-in user.
    """
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        # Return the profile of the user making the request
        return self.request.user.profile


class ProfilePictureUploadView(generics.UpdateAPIView):
    """
    Handles uploading/updating a profile picture for the logged-in user.
    """
    serializer_class = ProfilePictureUpdateSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        # Return the profile of the user making the request
        return self.request.user.profile
