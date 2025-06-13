from django.db import models
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

# This function will define the upload path for profile pictures
def profile_picture_path(instance, filename):
    return f'profile_pics/user_{instance.user.id}/{filename}'

class Profile(models.Model):
    class Role(models.TextChoices):
        KITCHEN_MEMBER = 'MEMBER', 'Kitchen Member'
        KITCHEN_ADMIN = 'ADMIN', 'Kitchen Admin'

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, primary_key=True, related_name='profile')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.KITCHEN_MEMBER)
    
    # NEW: Add an ImageField to store profile pictures.
    # `upload_to` specifies the directory. `null=True, blank=True` makes it optional.
    profile_picture = models.ImageField(upload_to=profile_picture_path, null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

    # NEW: A property to easily get the picture's URL
    @property
    def profile_picture_url(self):
        if self.profile_picture and hasattr(self.profile_picture, 'url'):
            return self.profile_picture.url
        return None

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)