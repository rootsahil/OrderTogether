from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Profile

User = get_user_model()

class UserRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=Profile.Role.choices, default=Profile.Role.KITCHEN_MEMBER)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with that username already exists.")
        return value

    def create(self, validated_data):
        username = validated_data['username']
        password = validated_data['password']
        role = validated_data.get('role', Profile.Role.KITCHEN_MEMBER)

        user = User.objects.create_user(username=username, password=password)
        profile = Profile.objects.get(user=user)
        profile.role = role
        profile.save()
        return profile

    def to_representation(self, instance):
        # instance is a Profile
        return {
            "username": instance.user.username,
            "role": instance.role,
        }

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
