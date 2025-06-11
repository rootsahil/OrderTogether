from rest_framework import serializers
from .models import Profile

class ProfileSerializer(serializers.ModelSerializer):
    # Expose the username from the related user model
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Profile
        # Add the new profile_picture_url to the fields
        fields = ['username', 'role', 'profile_picture_url']

class ProfilePictureUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        # This serializer is only used for updating the picture
        fields = ['profile_picture']
