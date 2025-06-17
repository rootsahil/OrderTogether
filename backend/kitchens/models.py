# kitchens/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import uuid
from django.utils.text import slugify


class Kitchen(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        max_length=100, help_text="e.g., 'Devonleigh Floor 3 Kitchen'")
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='administered_kitchens')
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name='kitchens', blank=True)
    pending_requests = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name='pending_kitchen_requests', blank=True)

    # Add theme relationship
    theme = models.ForeignKey(
        'Theme', on_delete=models.SET_NULL, null=True, blank=True, related_name='kitchens')

    created_at = models.DateTimeField(auto_now_add=True)

    class Weekday(models.IntegerChoices):
        MONDAY = 0, 'Monday'
        TUESDAY = 1, 'Tuesday'
        WEDNESDAY = 2, 'Wednesday'
        THURSDAY = 3, 'Thursday'
        FRIDAY = 4, 'Friday'
        SATURDAY = 5, 'Saturday'
        SUNDAY = 6, 'Sunday'

    class TimeSlot(models.TextChoices):
        MORNING = 'MORNING', 'Morning (9am-12pm)'
        AFTERNOON = 'AFTERNOON', 'Afternoon (1pm-4pm)'
        EVENING = 'EVENING', 'Evening (5pm-8pm)'

    delivery_day = models.IntegerField(
        choices=Weekday.choices, null=True, blank=True)
    delivery_time_slot = models.CharField(
        max_length=10, choices=TimeSlot.choices, null=True, blank=True)

    def __str__(self):
        return self.name


def get_expiry_date():
    """Returns a datetime object 48 hours from now."""
    return timezone.now() + timedelta(days=2)


class KitchenInvitation(models.Model):
    """
    Stores a unique, one-time-use token to invite a user to a kitchen.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kitchen = models.ForeignKey(
        Kitchen, on_delete=models.CASCADE, related_name='invitations')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, default=kitchen.admin)
    expires_at = models.DateTimeField(default=get_expiry_date)
    # We can add a 'uses' counter later if we want to limit it

    def is_valid(self):
        """Checks if the invitation is still valid."""
        return self.expires_at > timezone.now()

    def __str__(self):
        return f"Invitation for {self.kitchen.name} (exp: {self.expires_at.strftime('%Y-%m-%d %H:%M')})"


class Theme(models.Model):
    """
    Represents a cuisine theme that can be selected for kitchen activities.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        max_length=50, help_text="e.g., 'Chinese', 'Mexican', 'Italian'")
    slug = models.SlugField(max_length=50, unique=True,
                            help_text="URL-friendly version of name")
    emoji = models.CharField(
        max_length=10, help_text="Emoji representation (e.g., '🥢', '🌮')")
    color = models.CharField(
        max_length=7, help_text="Hex color code for UI (e.g., '#e74c3c')")
    description = models.TextField(
        blank=True, help_text="Optional description of the cuisine")
    is_active = models.BooleanField(
        default=True, help_text="Whether this theme is available for selection")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.emoji} {self.name}"
