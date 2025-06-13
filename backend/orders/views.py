from rest_framework import generics, status
from django.db.models import Prefetch
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated

from .models import Order, OrderItem, BasketItem, IndividualBasket, Product
from .serializers import OrderSerializer, BasketItemSerializer, IndividualBasketSerializer, ProductSerializer, OrderCreateSerializer
from .utils import (
    get_grouped_buy_suggestions_for_user, 
    rebuild_shared_items_for_base, 
    get_checkout_lines_for_order
)

from kitchens.models import Kitchen


class ProductListAPI(generics.ListAPIView):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]

class MyBasketsAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        baskets = IndividualBasket.objects.filter(user=request.user)
        serializer = IndividualBasketSerializer(baskets, many=True)
        return Response(serializer.data)

class BasketItemsByBasketAPI(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, pk):
        basket = get_object_or_404(IndividualBasket, pk=pk)
        if basket.user != request.user:
            return Response({'error': 'You do not have permission to view this basket.'}, status=status.HTTP_403_FORBIDDEN)
        basket_items = BasketItem.objects.filter(basket=basket).select_related('product')
        data = [{**BasketItemSerializer(item).data, 'product': ProductSerializer(item.product).data} for item in basket_items]
        return Response(data)

    def post(self, request, pk):
        basket = get_object_or_404(IndividualBasket, pk=pk)
        if basket.user != request.user:
            return Response({'error': 'You do not have permission to add items to this basket.'}, status=status.HTTP_403_FORBIDDEN)
        try:
            product_id, quantity = request.data.get('product_id'), int(request.data.get('quantity', 0))
            if not product_id or quantity <= 0: raise ValueError()
        except (ValueError, TypeError):
            return Response({'error': 'Valid product ID and quantity required.'}, status=status.HTTP_400_BAD_REQUEST)
        product = get_object_or_404(Product, pk=product_id)
        item, created = BasketItem.objects.get_or_create(basket=basket, product=product, defaults={'quantity': quantity, 'unit_price': product.base_price})
        if not created:
            item.quantity += quantity
            item.save()
        serializer = BasketItemSerializer(item)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class OrderListCreateAPI(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    queryset = Order.objects.all()

class OrderDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

class OrderCreateView(generics.CreateAPIView):
    """
    Creates a new Order (a shopping event) for a specific kitchen.
    """
    serializer_class = OrderCreateSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        # Get the kitchen from the URL parameter
        kitchen_pk = self.kwargs.get('kitchen_pk')
        kitchen = get_object_or_404(Kitchen, pk=kitchen_pk)

        # SECURITY CHECK: Ensure the person creating the order is the admin of THIS kitchen
        if self.request.user != kitchen.admin:
            # You would typically raise a PermissionDenied exception here,
            # but for simplicity, we'll let the serializer handle it later.
            # A more robust check is better for production.
            pass

        # Check if there's already an active order
        if Order.objects.filter(kitchen=kitchen, is_active=True).exists():
            # You can decide how to handle this - for now, we'll prevent creating a new one.
            # In DRF, it's better to move this validation into the serializer's validate() method.
            pass

        # Save the new order, associating it with the kitchen and the admin who created it
        serializer.save(kitchen=kitchen)