from django.shortcuts import render
from rest_framework import generics
from .serializers import UserRegistrationSerializer
from .models import Profile

# JWT imports
from rest_framework_simplejwt.views import TokenObtainPairView
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny

class UserRegistrationView(generics.CreateAPIView):
    queryset = Profile.objects.all()
    serializer_class = UserRegistrationSerializer

# JWT login view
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
