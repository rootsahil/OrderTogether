# serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import SharedCart, BasketItem, IndividualBasket, Product

User = get_user_model() 

class AvatarUserSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = ("id", "username")  

class SharedCartSerializer(serializers.ModelSerializer):
    users = serializers.SerializerMethodField()

    class Meta:
        model  = SharedCart
        fields = (
            "id", "delivery_at", "order_at",
            "total_amount", "has_free_delivery",
            "potential_savings",
            "users",                          # ← the new list
        )

    def get_users(self, cart):
        """
        Return distinct users that have at least one basket in this cart.
        """
        qs = (cart.individualbasket_set            # FK default related_name
                    .select_related("user")
                    .exclude(user__isnull=True)
                    .values_list("user", flat=True)
                    .distinct())
        users = User.objects.filter(id__in=qs)
        print(f"Serializing cart {cart.id}, users: {list(users.values_list('username', flat=True))}")
        return AvatarUserSerializer(users, many=True).data

    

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
