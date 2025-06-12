# views.py

from rest_framework import generics, status
from django.db.models import Prefetch
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from decimal import Decimal


from .models import SharedCart, SharedCartItem, BasketItem, IndividualBasket, Product
from .serializers import SharedCartSerializer, BasketItemSerializer, BasketSerializer, ProductSerializer, SharedCartItemSerializer, UserSerializer
from group_carts.utils2 import (get_suggestion_on_quantity_increase, get_suggestions_and_breakdown)

# Import our utils
from group_carts.utils import (
    get_grouped_buy_suggestions_for_user ,
    rebuild_shared_items_for_base,
    get_checkout_lines_for_shared_cart
)

User = get_user_model()
class UserByNameAPI(generics.ListAPIView):
   serializer_class = UserSerializer  # You'll need to create this
   
   def get_queryset(self):
       name = self.request.query_params.get('name', '')
       User = get_user_model()
       return User.objects.filter(username__icontains=name)

class BasketListAPI(generics.ListAPIView):
    queryset = IndividualBasket.objects.all()
    serializer_class = BasketSerializer

class BasketDetailAPI(generics.RetrieveUpdateDestroyAPIView):    
    queryset = IndividualBasket.objects.all()
    serializer_class = BasketSerializer

class ProductListAPI(generics.ListAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class ProductDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class BasketItemListAPI(generics.ListAPIView):
    queryset = BasketItem.objects.all()
    serializer_class = BasketItemSerializer

class BasketItemListCreateAPI(generics.ListCreateAPIView):
    serializer_class = BasketItemSerializer

    def get_queryset(self):
        # only items for this basket
        return BasketItem.objects.filter(basket_id=self.kwargs['pk'])

    # def perform_create(self, serializer):
    # # Get the basket instance instead of just the ID
    #     print(f"POST request - basket_id from URL: {self.kwargs.get('pk')}")
    #     print(f"Request data: {self.request.data}")
    #     basket = get_object_or_404(IndividualBasket, pk=self.kwargs['pk'])
    #     serializer.save(basket=basket)
class BasketItemByBasketProductAPI(APIView):
    """
    GET /api/baskets/{basket_id}/products/{product_id}/item/
    
    Returns the basket item for the specified basket and product combination.
    """
    def get(self, request, basket_id, product_id):
        basket_item = get_object_or_404(
            BasketItem, 
            basket_id=basket_id, 
            product_id=product_id
        )
        
        serializer = BasketItemSerializer(basket_item)
        return Response(serializer.data)
class BasketItemDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = BasketItem.objects.all()
    serializer_class = BasketItemSerializer

class BasketItemsByBasketAPI(APIView):
    """
    GET /api/baskets/{basket_id}/items/
    
    Returns all basket items belonging to the specified basket.
    """
    def get(self, request, pk):
        basket = get_object_or_404(IndividualBasket, pk=pk)
        basket_items = BasketItem.objects.filter(basket=basket).select_related('product')
        
        data = [{**BasketItemSerializer(item).data, 'product': ProductSerializer(item.product).data} for item in basket_items]
        
        return Response(data)
    
class SharedCartBasketsAPI(APIView):
   
    def get(self, request, pk):
        shared_cart = get_object_or_404(SharedCart, pk=pk)
        
        # Get all active baskets for this shared cart
        baskets = IndividualBasket.objects.filter(
            shared_cart=shared_cart,
            is_active=True
        ).order_by('-updated_at')
        
        serializer = BasketSerializer(baskets, many=True)
        
        return Response(serializer.data)

class SharedCartListAPI(generics.ListAPIView):
    queryset = SharedCart.objects.all()
    serializer_class = SharedCartSerializer

class SharedCartListCreateAPI(generics.ListCreateAPIView):
    serializer_class = SharedCartSerializer
    queryset = (
        SharedCart.objects
        .prefetch_related(                   # 1 query for carts + 1 for baskets+users
            Prefetch("individualbasket_set",
                     queryset=IndividualBasket.objects.select_related("user"))
        )
    )

class SharedCartDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = SharedCart.objects.all()
    serializer_class = SharedCartSerializer

class SharedCartSuggestionsAPI(APIView):
    def get(self, request, pk):
        shared_cart = get_object_or_404(SharedCart, pk=pk)
        basket_id = request.query_params.get('basket_id', None)
        print(f"basket ID: {basket_id}")    
        suggestions = get_grouped_buy_suggestions_for_user(shared_cart, basket_id)

        # def _dec(v: Decimal) -> str:
        #     return format(v, 'f') if isinstance(v, Decimal) else v
    
        return Response(suggestions)
    
class ProductSuggestionCheckAPI(APIView):
    """
    An API view to check for a grouped-buy suggestion when a product's
    quantity is updated.

    This endpoint expects a POST request with a JSON body containing:
    - "product_id": The ID of the product that was updated.
    - "basket_id": The ID of the user's basket.
    """
    def post(self, request, *args, **kwargs):
        cart_id = request.data.get('cart_id')

        if not cart_id:
            return Response(
                {'error': 'product_id and basket_id are required in the request body.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Call the utility function with the provided IDs
        suggestion = get_suggestions_and_breakdown(
            shared_cart_id=cart_id
        )

        # The utility function returns a suggestion dict or None.
        # We return the suggestion dict or an empty one for consistency.
        response_data = suggestion if suggestion else {}
        
        return Response(response_data, status=status.HTTP_200_OK)
    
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

class SharedCartItemsListAPI(APIView):
    def get(self, request, pk):
        shared_cart = get_object_or_404(SharedCart, pk=pk)
        items = SharedCartItem.objects.filter(shared_cart=shared_cart)
        serializer = SharedCartItemSerializer(items, many=True)
        return Response(serializer.data)
    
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
                'basket_item_id': bi.id,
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
    
# Add user as pickup volunteer
class AddPickupVolunteerAPI(generics.CreateAPIView):
    """
    POST: Add a user as pickup volunteer to a cart
    URL: /carts/{cart_id}/volunteers/add/
    Body: {"user_id": 123}
    """
    queryset = SharedCart.objects.all()
    serializer_class = SharedCartSerializer
    lookup_url_kwarg = 'cart_id'
    
    def create(self, request, *args, **kwargs):
        cart = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Check if user is already a volunteer
        print(f"Pickup volunteers for this cart {cart.id}, {cart.pickup_volunteers}")
        if cart.pickup_volunteers.filter(id=user.id).exists():
            return Response({
                'message': 'User is already a pickup volunteer for this cart',
                'cart_id': str(cart.id)
            }, status=status.HTTP_200_OK)
        
        # Add user as volunteer
        cart.add_pickup_volunteer(user)
        print("Sucessfully added pickup volunteer.")
        return Response({
            'message': f'User {user.username} added as pickup volunteer',
            'cart': SharedCartSerializer(cart).data,
            'user_id': user.id,
            'volunteer_count': cart.pickup_volunteers.count()
        }, status=status.HTTP_201_CREATED)

# Remove user from pickup volunteers
class RemovePickupVolunteerAPI(generics.DestroyAPIView):
    """
    DELETE: Remove a user from pickup volunteers
    URL: /carts/{cart_id}/volunteers/remove/
    Body: {"user_id": 123}
    """
    queryset = SharedCart.objects.all()
    serializer_class = SharedCartSerializer
    lookup_url_kwarg = 'cart_id'
    
    def destroy(self, request, *args, **kwargs):
        cart = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Check if user is actually a volunteer
        if not cart.pickup_volunteers.filter(id=user.id).exists():
            return Response({
                'error': 'User is not a pickup volunteer for this cart'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Remove user from volunteers
        cart.remove_pickup_volunteer(user)
        
        return Response({
            'message': f'User {user.username} removed from pickup volunteers',
            'cart_id': str(cart.id),
            'user_id': user.id,
            'volunteer_count': cart.pickup_volunteers.count()
        }, status=status.HTTP_200_OK)


class SimulateRebuildSharedItemsAPI(APIView):
    """
    POST /api/shared-carts/<uuid:pk>/simulate-rebuild/
    Body: { "base_names": ["Eggs", "Chicken"] }

    Returns JSON:
    {
      "to_be_deleted": [ ... ],
      "remaining": [ ... ]
    }
    """
    def post(self, request, pk):
        shared_cart = get_object_or_404(SharedCart, pk=pk)
        base_names = request.data.get("base_names", [])

        # 1. Get all current SharedCartItems in this cart
        all_items = SharedCartItem.objects.filter(shared_cart=shared_cart)

        # 2. Simulate which would be deleted
        to_be_deleted = all_items.filter(product__base_name__in=base_names)
        remaining = all_items.exclude(id__in=to_be_deleted.values_list("id", flat=True))

        def serialize(item):
            return {
                "id": str(item.id),
                "product": {
                    "id": str(item.product.id),
                    "base_name": item.product.base_name,
                    "unit_quantity": str(item.product.unit_quantity),
                    "unit_label": item.product.unit_label
                },
                "quantity": str(item.quantity),
                "unit_price": str(item.unit_price)
            }

        return Response({
            "to_be_deleted": [serialize(i) for i in to_be_deleted],
            "remaining": [serialize(i) for i in remaining]
        })


class SharedCartBasketItemsAPI(APIView):
    """
    GET /shared-carts/{pk}/items/
    
    Returns all basket items from all active baskets belonging to the specified shared cart.
    """
    def get(self, request, pk):
        shared_cart = get_object_or_404(SharedCart, pk=pk)
        
        # Get all basket items from active baskets in this shared cart
        basket_items = BasketItem.objects.filter(
            basket__shared_cart=shared_cart,
            basket__is_active=True
        ).select_related('product', 'basket', 'basket__user')
        
        serializer = BasketItemSerializer(basket_items, many=True)
        return Response(serializer.data)
    
    # views.py


class ProductCategoryListAPI(APIView):
    """
    GET /products/categories/
    
    Returns a list of all available product categories.
    """
    def get(self, request, *args, **kwargs):
        # Get the category choices defined in the Product model
        categories = Product.CATEGORY_CHOICES
        
        # Extract the value (e.g., "Dairy", "Poultry") from each choice tuple
        category_list = [category[0] for category in categories]
        
        return Response(category_list)