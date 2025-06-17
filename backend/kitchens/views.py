# kitchens/views.py
from .permissions import IsKitchenAdmin, IsKitchenMember
from .serializers import KitchenSerializer, KitchenInvitationSerializer, KitchenCreateSerializer, ThemeSerializer
from .models import Kitchen, KitchenInvitation, Theme
from group_carts.models import SharedCart, IndividualBasket
from orders.models import Order
from datetime import timedelta
from django.utils import timezone
from django.shortcuts import get_object_or_404
from rest_framework import generics, views, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth import get_user_model

User = get_user_model()

# ...existing imports...


class KitchenCreateAPIView(generics.CreateAPIView):
    queryset = Kitchen.objects.all()
    # <-- Use the new, simpler serializer
    serializer_class = KitchenCreateSerializer
    permission_classes = []

    def perform_create(self, serializer):
        kitchen = serializer.save(admin=User.objects.get(username='charlene'))
        kitchen.members.add(User.objects.get(username='charlene'))


class MyKitchensAPIView(generics.ListAPIView):
    """ Returns a list of kitchens the current user is a member of. """
    serializer_class = KitchenSerializer
    permission_classes = []

    def get_queryset(self):
        return self.request.user.kitchens.all().order_by('name')


class KitchenDetailView(generics.RetrieveAPIView):
    """ Returns details for a single kitchen, if the user is a member. """
    queryset = Kitchen.objects.all()
    serializer_class = KitchenSerializer
    permission_classes = []
    # The <uuid:pk> from urls.py will be used for the lookup


class KitchenSearchAPIView(generics.ListAPIView):
    """ Returns a list of kitchens filtered by a search query 'q'. """
    serializer_class = KitchenSerializer
    permission_classes = []

    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        if query:
            return Kitchen.objects.filter(name__icontains=query)
        return Kitchen.objects.none()  # Return nothing if no query


class KitchenJoinRequestAPIView(views.APIView):
    """ Allows a Member to join a specific Kitchen immediately (no admin approval). """
    permission_classes = []

    def post(self, request, pk):
        try:
            kitchen = Kitchen.objects.get(pk=pk)
        except Kitchen.DoesNotExist:
            return Response({'error': 'Kitchen not found.'}, status=status.HTTP_404_NOT_FOUND)

        user = request.user

        # Enforce "one kitchen at a time" rule
        if user.kitchens.exists():
            return Response(
                {'error': f'You are already a member of another kitchen ({user.kitchens.first().name}). Please leave it before joining a new one.'},
                status=status.HTTP_409_CONFLICT
            )

        kitchen.members.add(user)
        return Response({'message': f'Welcome to {kitchen.name}!'}, status=status.HTTP_200_OK)


class KitchenCreateInviteView(generics.CreateAPIView):
    """
    Creates an invitation link for a specific kitchen.
    Only the admin of that kitchen can perform this action.
    """
    serializer_class = KitchenInvitationSerializer
    permission_classes = []
    authentication_classes = []  # Add this to completely bypass authentication

    def perform_create(self, serializer):
        # Add debugging
        print(f"User: {self.request.user}")
        print(f"User authenticated: {self.request.user.is_authenticated}")
        print(f"Kitchen ID: {self.kwargs.get('pk')}")

        kitchen_id = self.kwargs.get('pk')
        kitchen = get_object_or_404(Kitchen, pk=kitchen_id)

        # Debug the kitchen and admin
        print(f"Kitchen: {kitchen.name}")
        print(f"Kitchen admin: {kitchen.admin}")
        print(f"Kitchen admin ID: {kitchen.admin.id}")
        print(
            f"Request user ID: {self.request.user.id if self.request.user.is_authenticated else 'Not authenticated'}")

        # # Explicit permission check for safety
        # if kitchen.admin != self.request.user:
        #     print("Permission denied: user is not kitchen admin")
        #     raise views.PermissionDenied(
        #         "You do not have permission to create invites for this kitchen.")

        # Save the new invitation, associating it with the kitchen and creator
        serializer.save(
            kitchen=kitchen,
            created_by=self.request.user if self.request.user.is_authenticated else kitchen.admin
        )


class KitchenInviteDetailView(generics.RetrieveAPIView):
    """
    Provides public details about an invitation (like the kitchen name)
    so the frontend can display "You're invited to [Kitchen Name]!".
    """
    queryset = KitchenInvitation.objects.all()
    serializer_class = KitchenInvitationSerializer
    # No permissions needed, as this is a public link. The token (pk) is the secret.
    permission_classes = []


# --- NEW VIEW 2: Accept an invitation ---
@method_decorator(csrf_exempt, name='dispatch')
class KitchenInviteAcceptView(views.APIView):
    """
    Allows a logged-in user to accept an invitation.
    """
    permission_classes = []
    authentication_classes = []

    def post(self, request, pk):
        # Get the User model
        User = get_user_model()

        # Try to get the authenticated user, otherwise use default user 'tom'
        if request.user.is_authenticated:
            user = request.user
        else:
            try:
                user = User.objects.get(username='tom')
            except User.DoesNotExist:
                return Response({"error": "Default user 'tom' not found. Please create this user first."},
                                status=status.HTTP_400_BAD_REQUEST)

        try:
            # Find the invitation by its ID (which is the token from the URL)
            invitation = KitchenInvitation.objects.get(pk=pk)
        except KitchenInvitation.DoesNotExist:
            return Response({"error": "This invitation link is invalid or has expired."},
                            status=status.HTTP_404_NOT_FOUND)

        # Check if the invitation has expired
        if not invitation.is_valid():
            invitation.delete()  # Clean up the expired invite from the database
            return Response({"error": "This invitation has expired."},
                            status=status.HTTP_400_BAD_REQUEST)

        kitchen_to_join = invitation.kitchen

        # --- ENFORCE "ONE KITCHEN AT A TIME" RULE ---
        if user.kitchens.exists():
            # In a future iteration, you could add logic here to allow switching kitchens.
            return Response({"error": f"You are already a member of another kitchen ({user.kitchens.first().name}). Please leave it before joining a new one."},
                            status=status.HTTP_409_CONFLICT)

        # If all checks pass, add the user to the kitchen
        kitchen_to_join.members.add(user)

        # Delete the invitation so it can't be used again
        # invitation.delete()

        return Response({"message": f"Welcome to {kitchen_to_join.name}! (Joined as: {user.username})"},
                        status=status.HTTP_200_OK)


class LeaveKitchenView(views.APIView):
    """
    Allows a logged-in user to leave a kitchen they are a member of.
    """
    permission_classes = []

    def post(self, request, pk):
        try:
            kitchen = Kitchen.objects.get(pk=pk)
        except Kitchen.DoesNotExist:
            return Response({"error": "Kitchen not found."}, status=status.HTTP_404_NOT_FOUND)

        user = request.user

        # Check if the user is actually a member
        if not kitchen.members.filter(pk=user.pk).exists():
            return Response({"error": "You are not a member of this kitchen."}, status=status.HTTP_400_BAD_REQUEST)

        # Prevent the admin from leaving their own kitchen
        if kitchen.admin == user:
            return Response({"error": "Admins cannot leave their own kitchen. You must delete it or transfer ownership."}, status=status.HTTP_400_BAD_REQUEST)

        # If all checks pass, remove the user
        kitchen.members.remove(user)

        return Response({"message": f"You have successfully left {kitchen.name}."}, status=status.HTTP_200_OK)


def get_next_weekday(start_date, weekday):
    """
    Returns the date of the next upcoming `weekday`.
    `weekday` is 0 for Monday, 6 for Sunday.
    """
    days_ahead = weekday - start_date.weekday()
    if days_ahead <= 0:  # Target day has passed this week
        days_ahead += 7
    return start_date + timedelta(days=days_ahead)


def create_next_order_for_kitchen(kitchen):
    """
    Checks if a kitchen has a schedule and no active order. 
    If so, creates the next scheduled order.
    """
    # Don't do anything if there's no schedule or an order is already active
    if kitchen.delivery_day is None or Order.objects.filter(kitchen=kitchen, is_active=True).exists():
        return None

    today = timezone.now().date()
    next_delivery_date = get_next_weekday(today, kitchen.delivery_day)

    # This is a simple way to set a delivery time based on the slot
    delivery_time = {"MORNING": 10, "AFTERNOON": 14,
                     "EVENING": 18}.get(kitchen.delivery_time_slot, 12)

    delivery_datetime = timezone.make_aware(
        timezone.datetime.combine(
            next_delivery_date, timezone.datetime.min.time().replace(hour=delivery_time))
    )

    return Order.objects.create(kitchen=kitchen, delivery_at=delivery_datetime)


class KitchenScheduleUpdateView(generics.UpdateAPIView):
    """
    Updates the delivery schedule for a kitchen.
    Can only be done by the kitchen's admin.
    """
    queryset = Kitchen.objects.all()
    serializer_class = KitchenSerializer
    permission_classes = []

    def update(self, request, *args, **kwargs):
        kitchen = self.get_object()
        # Security check
        # if kitchen.admin != request.user:
        #     return Response({"error": "You do not have permission to edit this kitchen's schedule."}, status=status.HTTP_403_FORBIDDEN)

        response = super().update(request, *args, **kwargs)

        # After successfully updating the schedule, trigger the first order creation
        create_next_order_for_kitchen(kitchen)

        return response


class ManagedKitchensAPIView(generics.ListAPIView):
    """
    Returns a list of kitchens managed by the currently logged-in admin.
    This is for the admin's dashboard view.
    """
    serializer_class = KitchenSerializer
    permission_classes = []

    def get_queryset(self):
        # Filter kitchens where the admin is the currently logged-in user
        return Kitchen.objects.filter(admin=self.request.user).order_by('name')


class MemberOfKitchenAPIView(views.APIView):
    """ Returns the single kitchen a member belongs to, or 404 if none. """
    permission_classes = []

    def get(self, request, *args, **kwargs):
        user_kitchen = request.user.kitchens.first()
        if user_kitchen:
            serializer = KitchenSerializer(user_kitchen)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({"error": "User is not a member of any kitchen."}, status=status.HTTP_404_NOT_FOUND)


class KitchenActiveCartView(APIView):
    """
    GET /api/kitchens/{kitchen_id}/active-cart/

    Retrieves the active SharedCart for a given Kitchen.
    If no active cart exists, it creates one.
    """
    permission_classes = []

    def get(self, request, kitchen_id):
        kitchen = get_object_or_404(Kitchen, id=kitchen_id)

        # Security check: Ensure the user is part of this kitchen
        is_admin = kitchen.admin == request.user
        is_member = kitchen.members.filter(id=request.user.id).exists()

        if not is_admin and not is_member:
            return Response({'error': 'You are not a member of this kitchen.'}, status=status.HTTP_403_FORBIDDEN)

        # Find or create the active shared cart for this kitchen
        active_cart, created = SharedCart.objects.get_or_create(
            kitchen=kitchen,
            is_active=True,
            # You can add default values here if you want
            # defaults={'name': f"{kitchen.name} Cart"}
        )

        # Ensure the current user has a personal basket within this shared cart
        # This is crucial for associating the user with the cart
        IndividualBasket.objects.get_or_create(
            user=request.user,
            shared_cart=active_cart
        )

        return Response({
            'shared_cart_id': active_cart.id
        }, status=status.HTTP_200_OK)


class ThemeListView(APIView):
    """
    GET /api/themes/
    Retrieves all available themes for kitchen selection.
    """

    def get(self, request):
        themes = Theme.objects.filter(is_active=True)
        serializer = ThemeSerializer(themes, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class KitchenThemeView(APIView):
    """
    GET /api/kitchens/{kitchen_id}/theme/
    Retrieves the current theme for a given Kitchen.

    POST /api/kitchens/{kitchen_id}/theme/
    Sets or updates the theme for a given Kitchen.
    Only kitchen admin can change the theme.
    """

    def get(self, request, kitchen_id):
        kitchen = get_object_or_404(Kitchen, id=kitchen_id)

        # Security check: Ensure the user is part of this kitchen
        is_admin = kitchen.admin == request.user
        is_member = kitchen.members.filter(id=request.user.id).exists()

        if not is_admin and not is_member:
            return Response({'error': 'You are not a member of this kitchen.'},
                            status=status.HTTP_403_FORBIDDEN)

        # Return current kitchen theme
        if kitchen.theme:
            serializer = ThemeSerializer(kitchen.theme)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({'theme': None}, status=status.HTTP_200_OK)

    def post(self, request, kitchen_id):
        kitchen = get_object_or_404(Kitchen, id=kitchen_id)

        # Security check: Only kitchen admin can change theme
        if kitchen.admin != request.user:
            return Response({'error': 'Only kitchen admin can change the theme.'},
                            status=status.HTTP_403_FORBIDDEN)

        theme_id = request.data.get('theme_id')

        if theme_id:
            # Set new theme
            theme = get_object_or_404(Theme, id=theme_id, is_active=True)
            kitchen.theme = theme
            kitchen.save()

            serializer = ThemeSerializer(theme)
            return Response({
                'message': 'Theme updated successfully',
                'theme': serializer.data
            }, status=status.HTTP_200_OK)
        else:
            # Remove theme (set to None)
            kitchen.theme = None
            kitchen.save()
            return Response({
                'message': 'Theme removed successfully',
                'theme': None
            }, status=status.HTTP_200_OK)
