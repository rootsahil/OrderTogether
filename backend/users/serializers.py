from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Profile

User = get_user_model()

class UserRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=Profile.Role.choices, default=Profile.Role.KITCHEN_MEMBER)

    def create(self, validated_data):
        username = validated_data['username']
        password = validated_data['password']
        role = validated_data.get('role', Profile.Role.KITCHEN_MEMBER)

        user = User.objects.create_user(username=username, password=password)
        profile = Profile.objects.get(user=user)
        profile.role = role
        profile.save()
        return profile