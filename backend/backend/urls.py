"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# urls.py
from django.urls import path
from group_carts.views import (
    SharedCartListAPI,
    SharedCartDetailAPI,
    SharedCartCreateAPI,
    SharedCartSuggestionsAPI,
    SharedCartRebuildAPI,
    SharedCartCheckoutAPI,
    BasketItemListAPI,
    BasketItemDetailAPI,
    BasketListAPI,
    BasketDetailAPI
)
from django.contrib import admin

urlpatterns = [
    path('admin/', admin.site.urls),

    path('baskets/', BasketListAPI.as_view(), name='basket-list'),
    path('baskets/<uuid:pk>/', BasketDetailAPI.as_view(), name='basket-detail'),

    path('basket-items/', BasketItemListAPI.as_view(), name='basketitem-list'),
    path('basket-items/<uuid:pk>/', BasketItemDetailAPI.as_view(), name='basketitem-detail'),

    path('shared-carts/', SharedCartListAPI.as_view(), name='sharedcart-list'),
    path('shared-carts/<uuid:pk>/', SharedCartDetailAPI.as_view(), name='sharedcart-detail'),
    path('shared-carts/<uuid:pk>/create/', SharedCartCreateAPI.as_view(), name='sharedcart-create'),
    path('shared-carts/<uuid:pk>/suggestions/', SharedCartSuggestionsAPI.as_view(), name='sharedcart-suggestions'),
    path('shared-carts/<uuid:pk>/rebuild/', SharedCartRebuildAPI.as_view(), name='sharedcart-rebuild'),
    path('shared-carts/<uuid:pk>/checkout/', SharedCartCheckoutAPI.as_view(), name='sharedcart-checkout'),
]
