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
    ProductListAPI,
)
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # This points to the built-in Django admin site
    path('admin/', admin.site.urls),
    path('users/search/', UserByNameAPI.as_view(), name='user-search'),

    path('products/', ProductListAPI.as_view(), name='product-list'),
    path('products/<uuid:pk>/', ProductDetailAPI.as_view(), name='product-detail'),

    path('baskets/<uuid:pk>/itemscreate/', BasketItemListCreateAPI.as_view(),name='basket-item-list'),
    # This tells Django that any URL starting with 'api/auth/' should be handled
    # by the urls.py file inside your 'users' app.
    path('api/auth/', include('users.urls', namespace='users')),

    # This handles all URLs starting with 'api/kitchens/'
    path('api/kitchens/', include('kitchens.urls', namespace='kitchens')),

    # This handles all other API urls (products, baskets, orders, etc.)
    path('api/', include('orders.urls', namespace='orders')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


# """
# URL configuration for backend project.

# The `urlpatterns` list routes URLs to views. For more information please see:
#     https://docs.djangoproject.com/en/5.2/topics/http/urls/
# Examples:
# Function views
#     1. Add an import:  from my_app import views
#     2. Add a URL to urlpatterns:  path('', views.home, name='home')
# Class-based views
#     1. Add an import:  from other_app.views import Home
#     2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
# Including another URLconf
#     1. Import the include() function: from django.urls import include, path
#     2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
# """
# # urls.py

# from orders.views import (
#     SharedCartListCreateAPI,
#     SharedCartDetailAPI,
#     SharedCartSuggestionsAPI,
#     SharedCartRebuildAPI,
#     SharedCartCheckoutAPI,
#     BasketItemListAPI,
#     BasketItemDetailAPI,
#     BasketListAPI,
#     BasketDetailAPI,
#     BasketItemsByBasketAPI
# )
# from django.contrib import admin
# from api import views as api_views
# from django.urls import path, include

# urlpatterns = [
#     path('admin/', admin.site.urls),

#     # Add /api/ prefix to all your data endpoints for consistency
#     path('api/baskets/', BasketListAPI.as_view(), name='basket-list'),
#     path('api/baskets/<uuid:pk>/', BasketDetailAPI.as_view(), name='basket-detail'),
#     path('api/baskets/<uuid:pk>/items/', BasketItemsByBasketAPI.as_view(), name="items-by-basket"),

#     # This is the endpoint for creating a NEW BasketItem (POST)
#     path('api/basket-items/', BasketItemListAPI.as_view(), name='basketitem-list-create'),

#     # This is the endpoint for updating/deleting a SPECIFIC BasketItem (PATCH, DELETE)
#     path('api/basket-items/<uuid:pk>/', BasketItemDetailAPI.as_view(), name='basketitem-detail'),
#     path('shared-carts/', SharedCartListCreateAPI.as_view(), name='sharedcart-list'),
    path('shared-carts/<uuid:pk>/items', SharedCartBasketItemsAPI.as_view(), name='sharedcart-basketitems'),
#     path('shared-carts/<uuid:pk>/', SharedCartDetailAPI.as_view(), name='sharedcart-detail'),
    path('shared-cart/<uuid:pk>/items/', SharedCartBasketItemsAPI.as_view(), name='shared-cart-basket-items-api'),
#     path('shared-carts/<uuid:pk>/suggestions/', SharedCartSuggestionsAPI.as_view(), name='sharedcart-suggestions'),
#     path('shared-carts/<uuid:pk>/rebuild/', SharedCartRebuildAPI.as_view(), name='sharedcart-rebuild'),
#     path('shared-carts/<uuid:pk>/checkout/', SharedCartCheckoutAPI.as_view(), name='sharedcart-checkout'),
    path('shared-carts/<uuid:cart_id>/volunteers/add/', AddPickupVolunteerAPI.as_view(), name='add-pickup-volunteer'),
    path('shared-carts/<uuid:cart_id>/volunteers/remove/', RemovePickupVolunteerAPI.as_view(), name='remove-pickup-volunteer'),
    path('shared-carts/<uuid:pk>/shared-items/', SharedCartItemsListAPI.as_view(), name='sharedcart-items'),
    path('shared-carts/<uuid:pk>/simulate-rebuild/', SimulateRebuildSharedItemsAPI.as_view(), name='sharedcart-simulate-rebuild'),

#     path('api/auth/get-csrf-token/', api_views.get_csrf_token, name='get-csrf-token'),
#     path('api/auth/login/', api_views.login_view, name='api-login'),
#     path('api/auth/logout/', api_views.logout_view, name='api-logout'),
#     path('api/auth/check-status/', api_views.check_auth_status_view, name='api-check-auth-status'),
#     path('api/auth/register/', api_views.register_view, name='api-register'), # <<< ADD THIS LINE
#     path('api/my-active-carts/', api_views.my_active_group_carts_view, name='my-active-carts'),

#     path('api/my-personal-baskets/', api_views.MyPersonalBasketsAPIView.as_view(), name='my-personal-baskets'),

#     path('api/products/', api_views.ProductListAPIView.as_view(), name='product-list'),

#     path('api/kitchens/create/', api_views.KitchenCreateAPIView.as_view(), name='kitchen-create'),
#     path('api/kitchens/search/', api_views.KitchenSearchAPIView.as_view(), name='kitchen-search'),
#     path('api/kitchens/<uuid:pk>/join/', api_views.KitchenJoinRequestAPIView.as_view(), name='kitchen-join'),
#     path('api/my-kitchens/', api_views.MyKitchenAPIView.as_view(), name='my-kitchens-list'),

#     path('api/kitchens/', include('kitchens.urls', namespace='kitchens')),
#     path('api/cart/', include('group_carts.urls', namespace='group_carts')),

# ]
