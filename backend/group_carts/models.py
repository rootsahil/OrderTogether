# models.py
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
import uuid

class Product(models.Model):
    """Base product catalog"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    image_url = models.URLField(blank=True, null=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    unit_label = models.CharField(max_length=50, default='pc')  # 'pc', 'g', 'L', '6-pack', etc.
    can_share = models.BooleanField(default=False)  # Whether this product can be shared/bulk purchased
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.unit_label})"


class SharedCart(models.Model):
    """Shared cart for group orders"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    # organizer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='organized_carts')
    order_date = models.DateField()
    # pickup_volunteer = models.ForeignKey(
    #     User, 
    #     on_delete=models.SET_NULL, 
    #     null=True, 
    #     blank=True,
    #     related_name='volunteer_carts'
    # )
    free_delivery_threshold = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=Decimal('40.00')
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    total_amount = models.FloatField()
    is_added = models.BooleanField(default=False)
    has_free_delivery = models.BooleanField()
    potential_savings = models.FloatField()
    def __str__(self):
        return f"{self.name} - {self.order_date}"


class IndividualBasket(models.Model):
    """Individual user's shopping basket"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='baskets')
    sharedCart = models.ForeignKey(SharedCart, on_delete=models.CASCADE)
    name = models.CharField(max_length=200, default="My Basket")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s {self.name}"

    @property
    def total_amount(self):
        """Calculate total from all basket items"""
        total = Decimal('0.00')
        for item in self.basket_items.all():
            total += item.total_price
        return total

    @property
    def item_count(self):
        """Total number of items in basket"""
        return sum(item.quantity for item in self.basket_items.all())


class BasketItem(models.Model):
    """Items in individual baskets"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    basket = models.ForeignKey(IndividualBasket, on_delete=models.CASCADE, related_name='basket_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)  # Price when added
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('basket', 'product')  # One product per basket

    def __str__(self):
        return f"{self.product.title} x{self.quantity} in {self.basket}"

    @property
    def total_price(self):
        return self.unit_price * self.quantity

    def save(self, *args, **kwargs):
        """Auto-set unit price from product if not provided"""
        if not self.unit_price:
            self.unit_price = self.product.base_price
        super().save(*args, **kwargs)