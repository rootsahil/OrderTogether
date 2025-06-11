from django.shortcuts import render
from rest_framework import generics
from .serializers import UserRegistrationSerializer
from .models import Profile

# JWT imports
from rest_framework_simplejwt.views import TokenObtainPairView

class UserRegistrationView(generics.CreateAPIView):
    queryset = Profile.objects.all()
    serializer_class = UserRegistrationSerializer

# JWT login view
class UserLoginView(TokenObtainPairView):
    """
    Takes a set of user credentials and returns an access and refresh JSON web token pair.
    """
    pass