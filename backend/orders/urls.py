from django.urls import path
from . import views
from orders.views import OrderCreateView

app_name = 'orders'

urlpatterns = [
    # Product routes
    path('products/', views.ProductListAPI.as_view(), name='product-list'),

    # Individual Basket routes
    path('baskets/', views.MyBasketsAPIView.as_view(), name='my-basket-list'),
    path('baskets/<uuid:pk>/items/', views.BasketItemsByBasketAPI.as_view(), name='basket-item-list'),

    # Order routes
    path('orders/', views.OrderListCreateAPI.as_view(), name='order-list-create'),
    path('orders/<uuid:pk>/', views.OrderDetailAPI.as_view(), name='order-detail'),
]
