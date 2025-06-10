# serializers.py
from rest_framework import serializers
from .models import SharedCart, ShoppingListItem, IndividualShoppingList, Product, SharedCartItem
from django.contrib.auth import get_user_model
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = '__all__'  # or list fields explicitly
        
User = get_user_model() 

class AvatarUserSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = ("id", "username")  

class SharedCartSerializer(serializers.ModelSerializer):
    users = serializers.SerializerMethodField()
    pickup_volunteers = AvatarUserSerializer(many=True, read_only=True)  # Direct nested serializer

    class Meta:
        model  = SharedCart
        fields = (
            "id", "delivery_at", "order_at",
            "total_amount", "has_free_delivery",
            "potential_savings", "pickup_volunteers",
            "users",                          # ← the new list
        )

    def get_users(self, cart):
        """
        Return distinct users that have at least one shopping list in this cart.
        """
        qs = (cart.individualshoppinglist_set            # FK default related_name
                    .select_related("user")
                    .exclude(user__isnull=True)
                    .values_list("user", flat=True)
                    .distinct())
        users = User.objects.filter(id__in=qs)
        print(f"Serializing cart {cart.id}, users: {list(users.values_list('username', flat=True))}")
        return AvatarUserSerializer(users, many=True).data



<<<<<<< HEAD

=======
class ShoppingListItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShoppingListItem # Assuming ShoppingListItem is related to SharedCart
        fields = '__all__'  # or list fields explicitly
>>>>>>> ed1b9f508aadbcbfd4e5e0a8a3bf8f8974c5b8c4
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product # Assuming ShoppingListItem is related to SharedCart
        fields = '__all__'  # or list fields explicitly

<<<<<<< HEAD
class BasketItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), 
        source='product', 
        write_only=True
    )
    
    class Meta:
        model = BasketItem
        fields = '__all__'
class BasketSerializer(serializers.ModelSerializer):
=======

class ShoppingListSerializer(serializers.ModelSerializer):
>>>>>>> ed1b9f508aadbcbfd4e5e0a8a3bf8f8974c5b8c4
    user = serializers.StringRelatedField()  # Uses the User model's __str__ method

    class Meta:
        model = IndividualShoppingList  # Assuming IndividualShoppingList is the model for shopping lists
        fields = '__all__'  # or list fields explicitly

class SharedCartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = SharedCartItem
        fields = '__all__'  # Or list fields explicitly if needed
