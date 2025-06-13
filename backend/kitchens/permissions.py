# kitchens/permissions.py
from rest_framework import permissions
from users.models import Profile

class IsKitchenAdmin(permissions.BasePermission):
    """
    Custom permission to only allow users with the KITCHEN_ADMIN role.
    """
    message = "You must be a Kitchen Admin to perform this action."

    def has_permission(self, request, view):
        # Assumes the user object has a 'profile' attribute from the users app
        return (
            request.user and
            request.user.is_authenticated and
            hasattr(request.user, 'profile') and
            request.user.profile.role == Profile.Role.KITCHEN_ADMIN
        )

class IsKitchenMember(permissions.BasePermission):
    """
    Custom permission to only allow members of a kitchen to view it.
    The 'obj' passed in by DRF will be a Kitchen instance.
    """
    def has_object_permission(self, request, view, obj):
        return request.user in obj.members.all()