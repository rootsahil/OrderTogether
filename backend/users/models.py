from django.db import models
from django.contrib.auth.models import AbstractUser
from kitchen.models import Kitchen  # Make sure this import path matches your project structure


def user_profile_pic_path(instance, filename):
    # Upload to MEDIA_ROOT/profile_pics/user_<id>/<filename>
    return f'profile_pics/user_{instance.id}/{filename}'


class User(AbstractUser):
    is_customer = models.BooleanField(default=False)
    
    email = models.EmailField(null=True, blank=True)

    # Roles
    ROLE_CHOICES = (
        ('ADMIN', 'Kitchen Admin'),
        ('MEMBER', 'Kitchen Member'),
    )
    role = models.CharField(
        max_length=10, 
        choices=ROLE_CHOICES
    )
    kitchen = models.ForeignKey(
        Kitchen, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='members'
    )
    profile_picture = models.ImageField(
        upload_to=user_profile_pic_path, null=True, blank=True
    )

    def __str__(self):
        return self.username