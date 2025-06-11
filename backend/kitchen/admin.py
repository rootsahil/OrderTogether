from django.contrib import admin
from .models import Kitchen

# Register your models here.
@admin.register(Kitchen)
class KitchenAdmin(admin.ModelAdmin):
    list_display = ('name', 'admin', 'created_at', 'delivery_day', 'delivery_time_slot')
    search_fields = ('name', 'admin__username')
    list_filter = ('delivery_day', 'delivery_time_slot')
    ordering = ('-created_at',)

    def get_queryset(self, request):
        """Limit the queryset to kitchens the user administers."""
        qs = super().get_queryset(request)
        return qs.filter(admin=request.user)