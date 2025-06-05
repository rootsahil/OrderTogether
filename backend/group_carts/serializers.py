# serializers.py
from rest_framework import serializers
from .models import SharedCart, BasketItem, IndividualBasket, Product, SharedCartItem
from django.contrib.auth import get_user_model
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = '__all__'  # or list fields explicitly

class SharedCartSerializer(serializers.ModelSerializer):
    class Meta:
        model = SharedCart
        fields = '__all__'  # or list fields explicitly
        read_only_fields = ('confirmed_at',) # confirmed_at is set by the server

class BasketItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BasketItem # Assuming BasketItem is related to SharedCart
        fields = '__all__'  # or list fields explicitly
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product # Assuming BasketItem is related to SharedCart
        fields = '__all__'  # or list fields explicitly


class BasketSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()  # Uses the User model's __str__ method

    class Meta:
        model = IndividualBasket  # Assuming IndividualBasket is the model for baskets
        fields = '__all__'  # or list fields explicitly

class SharedCartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = SharedCartItem
        fields = '__all__'  # Or list fields explicitly if needed
