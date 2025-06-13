from django.contrib import admin
from . import models

@admin.register(models.Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'profile_picture_url')
    search_fields = ('user__username', 'user__email')
    list_filter = ('role',)
    
    def profile_picture_url(self, obj):
        return obj.profile_picture_url if obj.profile_picture_url else "No Picture"
    
    profile_picture_url.short_description = 'Profile Picture URL'