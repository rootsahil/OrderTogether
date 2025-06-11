from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Product, Offer, Order, IndividualBasket, BasketItem

# Re-defining SimpleUserSerializer here for simplicity.
# In a larger project, this might live in users/serializers.py and be imported.
User = get_user_model()
class SimpleUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']

class OfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offer
        fields = '__all__'

class ProductSerializer(serializers.ModelSerializer):
    offers = OfferSerializer(many=True, read_only=True)
    class Meta:
        model = Product
        fields = '__all__'

class BasketItemSerializer(serializers.ModelSerializer):
    product_details = ProductSerializer(source='product', read_only=True)
    basket = serializers.PrimaryKeyRelatedField(queryset=IndividualBasket.objects.all())
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    class Meta:
        model = BasketItem
        fields = ['id', 'basket', 'product', 'product_details', 'quantity', 'unit_price', 'can_share']
        read_only_fields = ['unit_price', 'product_details']

    def create(self, validated_data):
        product_obj = validated_data.get('product')
        validated_data['unit_price'] = product_obj.base_price
        return BasketItem.objects.create(**validated_data)

class IndividualBasketSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    items = BasketItemSerializer(many=True, read_only=True, source='basket_items')
    class Meta:
        model = IndividualBasket
        fields = ['id', 'name', 'user', 'order', 'items']

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['id', 'kitchen', 'delivery_at', 'order_at', 'is_active']


class OrderCreateSerializer(serializers.ModelSerializer):
    """
    Serializer used specifically for creating a new Order.
    It only needs to validate the delivery_at field.
    """
    class Meta:
        model = Order
        fields = ['delivery_at'] # We only need the delivery date from the user