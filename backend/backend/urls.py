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
<<<<<<< HEAD
    
    BasketItemListCreateAPI,
    BasketItemDetailAPI,
    BasketListAPI,
    BasketDetailAPI,
    BasketItemsByBasketAPI,
    SharedCartBasketsAPI,
=======
    ShoppingListItemListAPI,
    ShoppingListItemDetailAPI,
    ShoppingListListAPI,
    ShoppingListDetailAPI,
    ShoppingListItemsByShoppingListAPI,
    SharedCartShoppingListsAPI,
>>>>>>> ed1b9f508aadbcbfd4e5e0a8a3bf8f8974c5b8c4
    SharedCartItemsListAPI,
    SharedCartBasketItemsAPI,
    AddPickupVolunteerAPI,
    RemovePickupVolunteerAPI,
    UserByNameAPI,
    SimulateRebuildSharedItemsAPI,
<<<<<<< HEAD
    SharedCartListAPI,
    ProductDetailAPI,
    ProductListAPI,
=======
>>>>>>> ed1b9f508aadbcbfd4e5e0a8a3bf8f8974c5b8c4
)
from django.contrib import admin

urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/search/', UserByNameAPI.as_view(), name='user-search'),

<<<<<<< HEAD
    path('products/', ProductListAPI.as_view(), name='product-list'),
    path('products/<uuid:pk>/', ProductDetailAPI.as_view(), name='product-detail'),

    path('baskets/<uuid:pk>/itemscreate/', BasketItemListCreateAPI.as_view(),name='basket-item-list'),
    path('baskets/', BasketListAPI.as_view(), name='basket-list'),
    path('baskets/<uuid:pk>/', BasketDetailAPI.as_view(), name='basket-detail'),
    path('baskets/<uuid:pk>/items', BasketItemsByBasketAPI.as_view(), name="items-by-basket"),
    path('basket-items/<uuid:pk>/', BasketItemDetailAPI.as_view(), name='basketitem-detail'),
=======
    path('shopping-list-items/', ShoppingListItemListAPI.as_view(), name='shopping-list-item-list'),
    path('shopping-lists/', ShoppingListListAPI.as_view(), name='shopping-list-list'),
    path('shopping-lists/<uuid:pk>/', ShoppingListDetailAPI.as_view(), name='shopping-list-detail'),
    path('shopping-lists/<uuid:pk>/items', ShoppingListItemsByShoppingListAPI.as_view(), name="items-by-shopping-list"),
    path('shopping-list-items/<uuid:pk>/', ShoppingListItemDetailAPI.as_view(), name='shopping-list-item-detail'),
>>>>>>> ed1b9f508aadbcbfd4e5e0a8a3bf8f8974c5b8c4

    path('shared-carts/', SharedCartListCreateAPI.as_view(), name='sharedcart-list'),
    path('shared-carts/<uuid:pk>/items', SharedCartBasketItemsAPI.as_view(), name='sharedcart-basketitems'),
    path('shared-carts/<uuid:pk>/', SharedCartDetailAPI.as_view(), name='sharedcart-detail'),
    path('shared-cart/<uuid:pk>/shopping-lists/', SharedCartShoppingListsAPI.as_view(), name='shared-cart-shopping-lists-api'),
    path('shared-carts/<uuid:pk>/suggestions/', SharedCartSuggestionsAPI.as_view(), name='sharedcart-suggestions'),
    path('shared-carts/<uuid:pk>/rebuild/', SharedCartRebuildAPI.as_view(), name='sharedcart-rebuild'),
    path('shared-carts/<uuid:pk>/checkout/', SharedCartCheckoutAPI.as_view(), name='sharedcart-checkout'),
    path('shared-carts/<uuid:cart_id>/volunteers/add/', AddPickupVolunteerAPI.as_view(), name='add-pickup-volunteer'),
    path('shared-carts/<uuid:cart_id>/volunteers/remove/', RemovePickupVolunteerAPI.as_view(), name='remove-pickup-volunteer'),
    path('shared-carts/<uuid:pk>/shared-items/', SharedCartItemsListAPI.as_view(), name='sharedcart-items'),
    path('shared-carts/<uuid:pk>/simulate-rebuild/', SimulateRebuildSharedItemsAPI.as_view(), name='sharedcart-simulate-rebuild'),
]
