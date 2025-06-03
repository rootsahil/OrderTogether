# views.py

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from decimal import Decimal

from .models import SharedCart, SharedCartItem, BasketItem, IndividualBasket
from .serializers import SharedCartSerializer, BasketItemSerializer, BasketSerializer

# Import our utils
from group_carts.utils import (
    get_grouped_buy_suggestions_for_user ,
    rebuild_shared_items_for_base,
    get_checkout_lines_for_shared_cart
)

class BasketListAPI(generics.ListAPIView):
    queryset = IndividualBasket.objects.all()
    serializer_class = BasketSerializer

class BasketDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = IndividualBasket.objects.all()
    serializer_class = BasketSerializer
class BasketItemListAPI(generics.ListAPIView):
    queryset = BasketItem.objects.all()
    serializer_class = BasketItemSerializer

class BasketItemDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = BasketItem.objects.all()
    serializer_class = BasketItemSerializer

class SharedCartListAPI(generics.ListAPIView):
    queryset = SharedCart.objects.all()
    serializer_class = SharedCartSerializer


class SharedCartDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = SharedCart.objects.all()
    serializer_class = SharedCartSerializer


class SharedCartSuggestionsAPI(APIView):
   
    def get(self, request, pk):
        shared_cart = get_object_or_404(SharedCart, pk=pk)
        basket_id = request.query_params.get('basket_id', None)
        suggestions = get_grouped_buy_suggestions_for_user(shared_cart, basket_id)

        # def _dec(v: Decimal) -> str:
        #     return format(v, 'f') if isinstance(v, Decimal) else v

        def serialize(entry):
            return {
                # group-level fields
                'base_name'   : entry['base_name'],
                'unit_label'  : entry['unit_label'],
                'total_units' : entry['total_units'],
                'normal_cost' : entry['normal_cost'],
                'bulk_sku_id' : entry['bulk_sku_id'],
                'bulk_sku_name': entry['bulk_sku_name'],
                'bulk_cost'   : entry['bulk_cost'],

                # user-specific fields
                'user_units'              : entry['user_units'],
                'user_normal_cost'        : entry['user_normal_cost'],
                'user_share_of_bulk_cost' : entry['user_share_of_bulk_cost'],
                'user_savings'            : entry['user_savings'],

                'user_lines': [
                    {
                        'product_id'  : ln['product_id'],
                        'product_name': ln['product_name'],
                        'quantity'    : ln['quantity'],
                        'subtotal'    : ln['subtotal'],
                    }
                    for ln in entry['user_lines']
                ]
            }

        res = Response([serialize(s) for s in suggestions])
        print(res.data)
        return res
    
class SharedCartRebuildAPI(APIView):
    """
    POST /api/shared-carts/{pk}/rebuild/
    Body: { "base_name": "<the base_name to rebuild>" }

    Triggers rebuild_shared_items_for_base(shared_cart, base_name).
    Returns 204 No Content on success, 400 if base_name missing.
    """
    def post(self, request, pk):
        shared_cart = get_object_or_404(SharedCart, pk=pk)
        base_name = request.data.get('base_name', None)
        if not base_name:
            return Response(
                {"detail": "Missing 'base_name' in request body."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Trigger the rebuild
        rebuild_shared_items_for_base(shared_cart, base_name)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SharedCartCheckoutAPI(APIView):
    """
    GET /api/shared-carts/{pk}/checkout/

    Returns a JSON object with two keys:
      - "shared_items": [ ... ]  ← all SharedCartItem lines (bulk orders)
      - "leftover_items": [ ... ]  ← all BasketItem not aggregated
    """
    def get(self, request, pk):
        shared_cart = get_object_or_404(SharedCart, pk=pk)

        shared_qs, leftover_bis = get_checkout_lines_for_shared_cart(shared_cart)

        # Serialize SharedCartItem queryset:
        shared_data = [
            {
                'sharedcartitem_id': sci.id,
                'product_id': sci.product.id,
                'product_name': str(sci.product),
                'quantity': sci.quantity,
                'unit_price': sci.unit_price,
                'subtotal': sci.unit_price * sci.quantity,
            }
            for sci in shared_qs
        ]

        # Serialize BasketItem queryset:
        leftover_data = [
            {
                'basketitem_id': bi.id,
                'basket_id': bi.basket.id,
                'product_id': bi.product.id,
                'product_name': str(bi.product),
                'quantity': bi.quantity,
                'unit_price': bi.unit_price,
                'subtotal': bi.total_price,
            }
            for bi in leftover_bis
        ]

        return Response({
            'shared_items': shared_data,
            'leftover_items': leftover_data,
        })
