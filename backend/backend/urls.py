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
    SharedCartListCreateAPI,
    SharedCartDetailAPI,
    SharedCartSuggestionsAPI,
    SharedCartRebuildAPI,
    SharedCartCheckoutAPI,
    
    BasketItemListCreateAPI,
    BasketItemDetailAPI,
    BasketListAPI,
    BasketDetailAPI,
    BasketItemsByBasketAPI,
    SharedCartBasketsAPI,
    SharedCartItemsListAPI,
    SharedCartBasketItemsAPI,
    AddPickupVolunteerAPI,
    RemovePickupVolunteerAPI,
    UserByNameAPI,
    SimulateRebuildSharedItemsAPI,
    SharedCartListAPI,
    ProductDetailAPI,
    ProductCategoryListAPI,
    ProductListAPI,
)

from users.views import (
    UserRegistrationView, 
    UserLoginView,
    UserLogoutView,
)

from django.contrib import admin

urlpatterns = [
    path('admin/', admin.site.urls),

    path('users/search/', UserByNameAPI.as_view(), name='user-search'),
    path('users/register/', UserRegistrationView.as_view(), name='user-register'),
    path('users/login/', UserLoginView.as_view(), name='user-login'),
    path('users/logout/', UserLogoutView.as_view(), name='user-logout'),  # <-- add this line

    path('products/', ProductListAPI.as_view(), name='product-list'),
    path('products/<uuid:pk>/', ProductDetailAPI.as_view(), name='product-detail'),

    path('baskets/<uuid:pk>/itemscreate/', BasketItemListCreateAPI.as_view(),name='basket-item-list'),
    path('baskets/', BasketListAPI.as_view(), name='basket-list'),
    path('baskets/<uuid:pk>/', BasketDetailAPI.as_view(), name='basket-detail'),
    path('baskets/<uuid:pk>/items', BasketItemsByBasketAPI.as_view(), name="items-by-basket"),
    path('basket-items/<uuid:pk>/', BasketItemDetailAPI.as_view(), name='basketitem-detail'),

    path('products/categories/', ProductCategoryListAPI.as_view(), name='product-categories'),
    
    path('shared-carts/', SharedCartListCreateAPI.as_view(), name='sharedcart-list'),
    path('shared-carts/<uuid:pk>/items', SharedCartBasketItemsAPI.as_view(), name='sharedcart-basketitems'),
    path('shared-carts/<uuid:pk>/', SharedCartDetailAPI.as_view(), name='sharedcart-detail'),
    path('shared-cart/<uuid:pk>/items/', SharedCartBasketItemsAPI.as_view(), name='shared-cart-basket-items-api'),
    path('shared-carts/<uuid:pk>/suggestions/', SharedCartSuggestionsAPI.as_view(), name='sharedcart-suggestions'),
    path('shared-carts/<uuid:pk>/rebuild/', SharedCartRebuildAPI.as_view(), name='sharedcart-rebuild'),
    path('shared-carts/<uuid:pk>/checkout/', SharedCartCheckoutAPI.as_view(), name='sharedcart-checkout'),
    path('shared-carts/<uuid:cart_id>/volunteers/add/', AddPickupVolunteerAPI.as_view(), name='add-pickup-volunteer'),
    path('shared-carts/<uuid:cart_id>/volunteers/remove/', RemovePickupVolunteerAPI.as_view(), name='remove-pickup-volunteer'),
    path('shared-carts/<uuid:pk>/shared-items/', SharedCartItemsListAPI.as_view(), name='sharedcart-items'),
    path('shared-carts/<uuid:pk>/simulate-rebuild/', SimulateRebuildSharedItemsAPI.as_view(), name='sharedcart-simulate-rebuild'),
]
