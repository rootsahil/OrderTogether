from django.db import models
import uuid

class GroupCart(models.Model):
    def __str__(self):
        return f"GroupCart {self.id} - Delivery Date: {self.delivery_date}"

    CART_STATUS_CHOICES = {
        'active': 'Active',
        'completed': 'Completed',
        'cancelled': 'Cancelled',
    }

    # Card UID
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Delivery date for the cart
    delivery_date = models.DateField()

    # Products in the cart (stored as a JSON field)
    products = models.JSONField(default=list, help_text="List of products in the cart")

    # Total price of the cart
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, help_text="Total price of the cart")

    # Status of the cart (e.g., 'active', 'completed', 'cancelled')
    status = models.CharField(
        max_length=20,
        choices=CART_STATUS_CHOICES,
        default='active',
        help_text="Group cart status"
    )

    # Timestamps for creation and last update
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    