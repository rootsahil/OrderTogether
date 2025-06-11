from django.contrib import admin
from .models import Profile

# Register your models here.
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'profile_picture_display')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('profile_picture_preview',)

    def profile_picture_display(self, obj):
        return obj.profile_picture_url or "-"
    profile_picture_display.short_description = "Profile Picture URL"

    def profile_picture_preview(self, obj):
        if obj.profile_picture_url:
            return f'<img src="{obj.profile_picture_url}" width="50" height="50" />'
        return "-"
    profile_picture_preview.allow_tags = True
    profile_picture_preview.short_description = "Profile Picture Preview"