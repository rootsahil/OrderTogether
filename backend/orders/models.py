from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal
from datetime import timedelta, time
from django.utils import timezone
import uuid
# Correctly importing the Kitchen model from its new app
from kitchens.models import Kitchen

# === PRODUCT & OFFER MODELS ===
class Product(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    base_name = models.CharField(max_length=200)
    unit_quantity = models.DecimalField(max_digits=10, decimal_places=3, validators=[MinValueValidator(Decimal('0.001'))])
    UNIT_CHOICES = [('kg', 'kg'), ('g', 'g'), ('L', 'L'), ('ml', 'ml'), ('pc', 'pc')]
    unit_label = models.CharField(max_length=10, choices=UNIT_CHOICES, default='pc')
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    image_url = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    can_share = models.BooleanField(default=True) # Assuming this field is desired for utils
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        unique_together = ('base_name', 'unit_quantity', 'unit_label')
        ordering = ['base_name', 'unit_quantity']
    def __str__(self):
        return f"{self.base_name} ({self.unit_quantity}{self.unit_label})"

class Offer(models.Model):
    class OfferType(models.TextChoices):
        MULTI_BUY_PRICE = 'MB_PRICE', 'X for a fixed price'
        MULTI_BUY_QTY = 'MB_QTY', 'X for the price of Y'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    offer_type = models.CharField(max_length=10, choices=OfferType.choices)
    products = models.ManyToManyField(Product, related_name='offers')
    required_quantity_for_price = models.PositiveIntegerField(null=True, blank=True)
    offer_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    required_quantity_for_deal = models.PositiveIntegerField(null=True, blank=True)
    paid_quantity = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self):
        return self.name

# === ORDER & BASKET MODELS ===
def default_delivery_time():
    tomorrow = timezone.now().date() + timedelta(days=1)
    return timezone.make_aware(timezone.datetime.combine(tomorrow, timezone.datetime.min.time().replace(hour=12)))

class Order(models.Model): # RENAMED from SharedCart
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kitchen = models.ForeignKey(Kitchen, on_delete=models.CASCADE, related_name='orders')
    delivery_at = models.DateTimeField(default=default_delivery_time)
    order_at = models.DateTimeField(editable=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def save(self, *args, **kwargs):
        if self.delivery_at:
            delivery_local = timezone.localtime(self.delivery_at)
            cutoff_date = (delivery_local - timedelta(days=1)).date()
            twoPM = timezone.datetime.combine(cutoff_date, time(14, 0))
            self.order_at = timezone.make_aware(twoPM, delivery_local.tzinfo)
        super().save(*args, **kwargs)
    def __str__(self):
        return f"Order for {self.kitchen.name} on {self.delivery_at.strftime('%Y-%m-%d')}"

class IndividualBasket(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='order_baskets')
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True, related_name='individual_baskets')
    name = models.CharField(max_length=200, default="My Basket")
    def __str__(self):
        return f"{self.name} by {self.user.username}"

class BasketItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    basket = models.ForeignKey(IndividualBasket, on_delete=models.CASCADE, related_name='basket_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True)
    can_share = models.BooleanField(default=False)
    class Meta:
        unique_together = ('basket', 'product')
    def save(self, *args, **kwargs):
        if self.unit_price is None:
            self.unit_price = self.product.base_price
        super().save(*args, **kwargs)

class OrderItem(models.Model): # RENAMED from SharedCartItem
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    def __str__(self):
        return f"{self.quantity}x {self.product.base_name}"
