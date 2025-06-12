# backend/backend/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # 1. The Django Admin site
    path('admin/', admin.site.urls),

    # 2. Routes all authentication and user requests to the 'users' app
    path('api/auth/', include('users.urls')),

    # 3. Routes all kitchen-related requests to the 'kitchens' app
    path('api/kitchens/', include('kitchens.urls')),
    
    # 4. Routes all other requests (products, baskets, orders) to the 'orders' app
    path('api/', include('orders.urls')),
]

# This part is for serving user-uploaded files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)