from django.shortcuts import render
from rest_framework import generics
from .serializers import (UserRegistrationSerializer, ProfileSerializer, ProfilePictureUpdateSerializer)
from .models import Profile

# JWT imports
from rest_framework_simplejwt.views import TokenObtainPairView
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.middleware.csrf import get_token
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny

@ensure_csrf_cookie
def get_csrf_token_view(request):
    return JsonResponse({'detail': 'CSRF cookie set', 'csrfToken': get_token(request)})


class UserRegistrationView(generics.CreateAPIView):
    queryset = Profile.objects.all()
    serializer_class = UserRegistrationSerializer


class UserLoginView(TokenObtainPairView):
    """
    Takes a set of user credentials and returns an access and refresh JSON web token pair.
    """
    pass


class UserLogoutView(APIView):
    permission_classes = [AllowAny]  # Or IsAuthenticated if you want

    def post(self, request):
        # For JWT, just respond OK. For session auth, you could call logout(request)
        return Response({"message": "Logged out successfully."})

@ensure_csrf_cookie
def check_auth_status_view(request):
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        return JsonResponse({
            'isAuthenticated': True,
            'user': {'id': request.user.id, 'username': request.user.username, 'email': request.user.email, 'role': request.user.profile.role},
            'csrfToken': get_token(request)
        })
    return JsonResponse({'isAuthenticated': False, 'csrfToken': get_token(request)})

# --- Authentication Views ---

@ensure_csrf_cookie
def get_csrf_token_view(request):
    return JsonResponse({'detail': 'CSRF cookie set', 'csrfToken': get_token(request)})

# class UserLoginView(views.APIView):
#     permission_classes = [AllowAny]

#     def post(self, request, *args, **kwargs):
#         username = request.data.get('username')
#         password = request.data.get('password')
#         user = authenticate(request, username=username, password=password)
#         if user and hasattr(user, 'profile'):
#             login(request, user)
#             return Response({
#                 'message': 'Login successful',
#                 'user': {'id': user.id, 'username': user.username, 'email': user.email, 'role': user.profile.role}
#             })
#         return Response({'error': 'Invalid credentials or user profile is missing.'}, status=status.HTTP_401_UNAUTHORIZED)

# class UserLogoutView(views.APIView):
#     permission_classes = [IsAuthenticated]

#     def post(self, request, *args, **kwargs):
#         logout(request)
#         return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)


@ensure_csrf_cookie
def check_auth_status_view(request):
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        return JsonResponse({
            'isAuthenticated': True,
            'user': {'id': request.user.id, 'username': request.user.username, 'email': request.user.email, 'role': request.user.profile.role},
            'csrfToken': get_token(request)
        })
    return JsonResponse({'isAuthenticated': False, 'csrfToken': get_token(request)})


# class UserRegistrationView(views.APIView):
#     permission_classes = [AllowAny]

#     def post(self, request, *args, **kwargs):
#         try:
#             data = request.data
#             username = data.get('username')
#             email = data.get('email')
#             password = data.get('password')
#             role_from_frontend = data.get('role') # Get role from frontend

#             if not all([username, email, password, role_from_frontend]):
#                 return Response({'error': 'All fields are required.'}, status=status.HTTP_400_BAD_REQUEST)
            
#             # --- FIX: Map frontend role to database role ---
#             if role_from_frontend == 'KITCHEN_ADMIN':
#                 db_role = Profile.Role.KITCHEN_ADMIN  # This correctly resolves to 'ADMIN'
#             elif role_from_frontend == 'STUDENT': # Assuming 'STUDENT' from your form maps to MEMBER
#                 db_role = Profile.Role.KITCHEN_MEMBER # This correctly resolves to 'MEMBER'
#             else:
#                 return Response({'error': 'Invalid role specified.'}, status=status.HTTP_400_BAD_REQUEST)
#             # --- END FIX ---

#             if User.objects.filter(username=username).exists():
#                 return Response({'error': 'A user with this username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

#             user = User.objects.create_user(username=username, email=email, password=password)
            
#             # Use the corrected database role value
#             user.profile.role = db_role
#             user.profile.save()

#             login(request, user)
            
#             return Response({
#                 'message': 'Registration successful.',
#                 'user': {'id': user.id, 'username': user.username, 'email': user.email, 'role': user.profile.role}
#             }, status=status.HTTP_201_CREATED)

#         except Exception as e:
#             return Response({'error': f'An error occurred: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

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


