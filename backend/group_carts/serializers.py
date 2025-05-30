# serializers.py
from rest_framework import serializers
from .models import SharedCart
class SharedCartSerializer(serializers.ModelSerializer):
    class Meta:
        model = SharedCart
        fields = '__all__'  # or list fields explicitly
