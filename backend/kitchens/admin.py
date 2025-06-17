from django.contrib import admin
from .models import Kitchen, KitchenInvitation, Theme


@admin.register(Kitchen)
class KitchenAdmin(admin.ModelAdmin):
    """ This customizes how the Kitchens list is displayed in the admin. """
    list_display = ('name', 'admin', 'delivery_day',
                    'delivery_time_slot', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'admin__username')

    # This makes the multi-select box for members MUCH easier to use!
    filter_horizontal = ('members', 'pending_requests',)


@admin.register(KitchenInvitation)
class KitchenInvitationAdmin(admin.ModelAdmin):
    """ This customizes the Kitchen Invitations display. """
    list_display = ('kitchen', 'created_by', 'expires_at')
    list_filter = ('kitchen',)


@admin.register(Theme)
class ThemeAdmin(admin.ModelAdmin):
    list_display = ('name', 'emoji', 'color', 'is_active', 'created_at')
    prepopulated_fields = {"slug": ("name",)}
    list_filter = ('is_active',)
    search_fields = ('name', 'description', 'slug')
