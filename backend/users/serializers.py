from rest_framework import serializers
from .models import Profile

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = Profile
        fields = ('username', 'password', 'role', 'kitchen', 'profile_picture')

    def create(self, validated_data):
        user = Profile.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            role=validated_data.get('role', 'MEMBER'),
            kitchen=validated_data.get('kitchen'),
            profile_picture=validated_data.get('profile_picture')
        )
        return user