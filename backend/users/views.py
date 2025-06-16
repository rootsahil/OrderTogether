# users/views.py

# Django and DRF Imports
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.http import JsonResponse
from django.middleware.csrf import get_token
from rest_framework.decorators import api_view, permission_classes
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import generics, views, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken

# Local App Imports
from backend import settings

from .models import Profile
from .serializers import (
    UserSerializer,
    CookieTokenObtainPairSerializer,
    ProfileSerializer,
    ProfilePictureUpdateSerializer,
    RegisterSerializer
)

# This User model is the standard Django user
User = get_user_model()


# --- Authentication Views ---
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@ensure_csrf_cookie
def get_csrf_token_view(request):
    """
    Sets the CSRF cookie on the client and returns the token value.
    """
    return JsonResponse({
        'detail': 'CSRF cookie set',
        'csrfToken': get_token(request)
    })


# @ensure_csrf_cookie
# def check_auth_status_view(request):
#     """
#     Checks if a user is authenticated and returns their details.
#     """
#     print("Checking authentication status for user:", request.user)
#     print("User is authenticated:", request.user.is_authenticated)
#     print("User profile exists:", hasattr(request.user, 'profile'))
#     print("User profile role:", getattr(request.user.profile,
#           'role', None) if request.user.is_authenticated else None)
#     # Log the user details for debugging
#     if request.user.is_authenticated and hasattr(request.user, 'profile'):
#         return JsonResponse({
#             'isAuthenticated': True,
#             'user': {
#                 'id': request.user.id,
#                 'username': request.user.username,
#                 'email': request.user.email,
#                 'role': request.user.profile.role,
#                 'profile_picture_url': request.user.profile.profile_picture_url
#             },
#             'csrfToken': get_token(request)
#         })

#     return JsonResponse({
#         'isAuthenticated': False,
#         'csrfToken': get_token(request)
#     })


@api_view(["GET"])
@permission_classes([AllowAny])
def check_auth_status_view(request):
    print(request.user) # Should be a user object, not AnonymousUser
    print(request.auth) # Should be a token object if authenticated

    return Response({
        "isAuthenticated": True,
        "user": {
            'id': request.user.id,
            'username': request.user.username,
            'email': request.user.email,
            'role': request.user.profile.role,
            'profile_picture_url': request.user.profile.profile_picture_url
        }
    })


class CookieTokenObtainPairView(TokenObtainPairView):
    serializer_class = CookieTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        # standard JWT response
        jwt_response = super().post(request, *args, **kwargs)
        # grab the refresh token string
        refresh_token = jwt_response.data["refresh"]
        access_token = jwt_response.data["access"]

        # set as HTTP‑only cookies
        response = Response({"success": True})
        # cookie expires when the browser closes for access
        response.set_cookie(
            "access_token",
            access_token,
            httponly=True,
            secure=not settings.DEBUG,
            samesite="Lax",
            max_age=3600,  # 1h
        )
        # refresh can live longer
        response.set_cookie(
            "refresh_token",
            refresh_token,
            httponly=True,
            secure=not settings.DEBUG,
            samesite="Lax",
            max_age=86400,  # 1d
        )
        return response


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
            return Response({
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'role': user.profile.role,
                    'profile_picture_url': user.profile.profile_picture_url
                }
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


# class RegisterView(views.APIView):
#     """
#     Handles new user registration.
#     """
#     permission_classes = [AllowAny]

#     def post(self, request, *args, **kwargs):
#         try:
#             data = request.data
#             username = data.get('username')
#             email = data.get('email')
#             password = data.get('password')
#             role_from_frontend = data.get('role')

#             if not all([username, email, password, role_from_frontend]):
#                 return Response({'error': 'All fields are required.'}, status=status.HTTP_400_BAD_REQUEST)

#             # Map frontend role string to the correct model choice
#             if role_from_frontend == 'KITCHEN_ADMIN':
#                 db_role = Profile.Role.KITCHEN_ADMIN
#             elif role_from_frontend == 'STUDENT':
#                 db_role = Profile.Role.KITCHEN_MEMBER
#             else:
#                 return Response({'error': 'Invalid role specified.'}, status=status.HTTP_400_BAD_REQUEST)

#             if User.objects.filter(username=username).exists():
#                 return Response({'error': 'A user with this username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

#             user = User.objects.create_user(
#                 username=username, email=email, password=password
#             )

#             # Assign the role to the user's profile
#             user.profile.role = db_role
#             user.profile.save()

#             login(request, user)

#             return Response({
#                 'message': 'Registration successful.',
#                 'user': {
#                     'id': user.id,
#                     'username': user.username,
#                     'email': user.email,
#                     'role': user.profile.role,
#                     'profile_picture_url': user.profile.profile_picture_url
#                 }
#             }, status=status.HTTP_201_CREATED)

#         except Exception as e:
#             # General error handler for unexpected issues
#             return Response({'error': f'An error occurred: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

class RegisterView(views.APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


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
