# kitchens/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Kitchen, KitchenInvitation, Theme
# This will import the Order model from the 'orders' app, which we will create next.
# It's okay that it doesn't exist yet, as we aren't running the server.
from orders.models import Order
from users.models import Profile

User = get_user_model()

class MemberSerializer(serializers.ModelSerializer):
    profile_picture_url = serializers.CharField(source='profile.profile_picture_url', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'profile_picture_url']

class SimpleUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']

class KitchenCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Kitchen
        # This serializer only needs to handle the 'name' field for creation.
        fields = ['name']

class KitchenSerializer(serializers.ModelSerializer):
    # --- THIS IS THE FIX ---
    # Use the MemberSerializer to include profile pictures for all members.
    members = MemberSerializer(many=True, read_only=True)
    
    # We can keep the SimpleUserSerializer for the admin, since we only display their name.
    admin = SimpleUserSerializer(read_only=True)
    active_order = serializers.SerializerMethodField()

    delivery_day_display = serializers.CharField(source='get_delivery_day_display', read_only=True)
    delivery_time_slot_display = serializers.CharField(source='get_delivery_time_slot_display', read_only=True)

    class Meta:
        model = Kitchen
        fields = [
            'id', 'name', 'admin', 'members', 'created_at', 'active_order', 
            'delivery_day', 'delivery_time_slot', 
            'delivery_day_display', 'delivery_time_slot_display'
        ]
        # Make the new fields writeable for our update view
        extra_kwargs = {
            'delivery_day': {'required': True},
            'delivery_time_slot': {'required': True}
        }

    def get_active_order(self, kitchen_obj):
        active_order = Order.objects.filter(kitchen=kitchen_obj, is_active=True).first()
        if active_order:
            return {
                'id': active_order.id,
                'delivery_at': active_order.delivery_at
            }
        return None
    
class KitchenInvitationSerializer(serializers.ModelSerializer):
    """
    Serializer to represent the KitchenInvitation model.
    """
    # Use the existing KitchenSerializer to nest the kitchen details
    kitchen = KitchenSerializer(read_only=True)
    # Create a read-only field that generates the full, user-facing URL
    invite_link = serializers.SerializerMethodField()

    class Meta:
        model = KitchenInvitation
        fields = ['id', 'kitchen', 'expires_at', 'invite_link']
        read_only_fields = ['kitchen', 'expires_at', 'invite_link']

    def get_invite_link(self, obj):
        # NOTE: Replace 'http://localhost:5173' with your actual frontend URL in production
        return f"http://localhost:5173/join/{obj.id}"
    

class KitchenScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Kitchen
        fields = ("delivery_day", "delivery_time_slot")   # nothing else

class ThemeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Theme
        fields = ['id', 'name', 'slug', 'emoji', 'color', 'description']

class KitchenWithThemeSerializer(serializers.ModelSerializer):
    theme = ThemeSerializer(read_only=True)
    
    class Meta:
        model = Kitchen
        fields = ['id', 'name', 'theme', 'created_at']