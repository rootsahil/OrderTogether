# serializers.py
from rest_framework import serializers
from .models import SharedCart, BasketItem, IndividualBasket, Product
class SharedCartSerializer(serializers.ModelSerializer):
    class Meta:
        model = SharedCart
        fields = '__all__'  # or list fields explicitly

class BasketItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BasketItem # Assuming BasketItem is related to SharedCart
        fields = '__all__'  # or list fields explicitly
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product # Assuming BasketItem is related to SharedCart
        fields = '__all__'  # or list fields explicitly


# class BasketSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = IndividualBasket  # Assuming IndividualBasket is the model for baskets
#         fields = '__all__'  # or list fields explicitly

class BasketSerializer(serializers.ModelSerializer):
    # show the username as plain text
    user = serializers.SlugRelatedField(
        read_only=True,
        slug_field='username'
    )

    class Meta:
        model  = IndividualBasket
        fields = ('id', 'name', 'user', 'total_amount', 'items', 'item_count', 'is_active')
