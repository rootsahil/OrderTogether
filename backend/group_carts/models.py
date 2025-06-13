from django.db import models
from django.core.validators import MinValueValidator
from django.contrib.auth import get_user_model 
from decimal import Decimal
from datetime import datetime, timedelta, time   
from django.utils import timezone
import uuid
from kitchens.models import Kitchen

# Utility functions for default values
def default_delivery_time():
    tomorrow = timezone.now().date() + timedelta(days=1)
    return timezone.make_aware(
        timezone.datetime.combine(tomorrow, timezone.datetime.min.time().replace(hour=12))
    )

def default_order_time():
    # Default order time is 12:00 noon the day before delivery
    delivery_local = default_delivery_time()
    cutoff_date = (delivery_local - timedelta(days=1)).date()
    return timezone.make_aware(
        datetime.combine(cutoff_date, time(12, 0)),
        delivery_local.tzinfo
    )


# Models for products, individual baskets and group carts 
class Product(models.Model):
    """
    Single table holding every SKU.
    - `base_name` is the “group” or “family” (e.g. “Chicken breast”).
    - `unit_quantity` + `unit_label` define the package size (e.g. 500 g, 1 kg, 1 pc).
    - `base_price` is the price for exactly one of this SKU.
    - `can_share=True` means this SKU can participate in group-buy aggregation.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    base_name = models.CharField(max_length=200)
    unit_quantity = models.DecimalField(
        max_digits=6,                # total digits, adjust as needed
        decimal_places=3,            # e.g. 0.001 precision
        validators=[MinValueValidator(Decimal('0.001'))],
        blank=False, null=False,
        default=Decimal('1.000')
     )
    CATEGORY_CHOICES = [
        ("Others", "Others"),
        ("Fruit & Veg", "Fruit & Veg"),
        ("Meat & Fish", "Meat & Fish"),
        ("Dairy & Eggs", "Dairy & Eggs"),
        ("Bakery", "Bakery"),
        ("Snacks", "Snacks"),
        ("Drinks", "Drinks"),
    ]

    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='Miscellaneous')

    OFFER_CHOICES = [
        ("2 for £6", "2 for 6"),
        ("4 for £3", "4 for 3"),
        ("3 for £2", "3 for 2"),

    ]
    offer = models.CharField(max_length=20, choices=OFFER_CHOICES, blank=True, null=True)
    UNIT_CHOICES = [
        ('kg', 'kilogram'),
        ('pc', 'piece'),
        # add more if needed
    ]
    unit_label = models.CharField(max_length=10, choices=UNIT_CHOICES, default='pc')

    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    image_url = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('base_name', 'unit_quantity', 'unit_label')
        ordering = ['base_name', 'unit_quantity']

    def __str__(self):
        return f"{self.base_name} ({self.unit_quantity}{self.unit_label})"


class SharedCart(models.Model):
    """
    Represents a group-order “container” to which multiple IndividualBaskets belong.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kitchen = models.ForeignKey(Kitchen, on_delete=models.CASCADE, related_name='shared_carts', null=True, blank=True)
    delivery_at = models.DateTimeField(default=default_delivery_time)
    order_at = models.DateTimeField(editable=False, default=default_order_time)
    free_delivery_threshold = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('40.00')
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # (Optional denormalizations—can compute on the fly instead)
    total_amount = models.FloatField(default=0.0)
    potential_savings = models.FloatField(default=0.0)
    pickup_volunteers = models.ManyToManyField(
        get_user_model(),
        blank=True,
        related_name='pickup_carts',
        help_text="Users who are willing to pick up this cart"
    )
    def __str__(self):
        return f"{self.name} - {self.order_date}"
    
    def add_pickup_volunteer(self, user):
        self.pickup_volunteers.add(user)
    
    def remove_pickup_volunteer(self, user):
        self.pickup_volunteers.remove(user)
    
    def get_pickup_volunteers(self):
        return self.pickup_volunteers.all()
    
    def has_pickup_volunteers(self):
        return self.pickup_volunteers.exists()

    
    def confirm_order(self):
        """Sets the order as confirmed."""
        if not self.is_confirmed:
            self.is_confirmed = True
            self.confirmed_at = timezone.now()
            # Optional: Mark the cart as inactive for further edits once confirmed
            # self.is_active = False
            self.save(update_fields=['is_confirmed', 'confirmed_at']) # Add 'is_active' if you change it
            # Add any other logic here (e.g., sending notifications)
            return True
        return False # Already confirmed or unable to confirm

    def save(self, *args, **kwargs):
        if self.delivery_at:
            # Make sure we are working with an aware datetime
            delivery_local = timezone.localtime(self.delivery_at)

            # One day before, but with the same tzinfo
            cutoff_date = (delivery_local - timedelta(days=1)).date()
            noon = datetime.combine(cutoff_date, time(12, 0))
            self.order_at = timezone.make_aware(noon, delivery_local.tzinfo)

        super().save(*args, **kwargs)
    
    @property
    def has_free_delivery(self) -> bool:
        return self.total_amount >= self.free_delivery_threshold

    def __str__(self):
        return f"{self.delivery_at}"


class SharedCartItem(models.Model):
    """
    An “aggregated” line in the shared cart. Whenever the group decides to combine
    all BasketItem quantities of a given base_name into one or more SKUs,
    we delete any old SharedCartItem rows for that base_name and recreate exactly
    what’s needed. Each SharedCartItem is one SKU + quantity.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    shared_cart = models.ForeignKey(
        SharedCart,
        on_delete=models.CASCADE,
        related_name='shared_items'
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        validators=[MinValueValidator(Decimal('0.001'))]
    )
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('shared_cart', 'product')

    def __str__(self):
        return f"{self.product.base_name} ({self.product.unit_quantity}{self.product.unit_label}) ×{self.quantity}"


class IndividualBasket(models.Model):
    """
    A single user’s basket, belonging to a SharedCart.
    We keep these intact for history and in order to let users pull out or see their own items.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(     #   every basket row points to *one* user row
        get_user_model(),         #   (many-to-one relationship)
        null=True,  #   null=True allows for anonymous users
        on_delete=models.CASCADE,
        related_name='group_cart_baskets'
    )
    shared_cart = models.ForeignKey(SharedCart, on_delete=models.CASCADE, blank=True, null=True)
    name = models.CharField(max_length=200, default="My basket")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'shared_cart'],
                condition=models.Q(shared_cart__isnull=False),
                name='unique_user_basket_per_cart'
            )
        ]

    def __str__(self):
        username = self.user.username if self.user_id else "〈no-user〉"
        return f"{self.name} by {username}"

    @property
    def total_amount(self):
        total = Decimal('0.00')
        for item in self.basket_items.all():
            total += item.total_price
        return total

    @property
    def item_count(self):
        return sum(item.quantity for item in self.basket_items.all())
    
    @property
    def items(self):
        """
        Returns a list of BasketItem objects in this basket.
        """
        return (str(item) for item in self.basket_items.all())


class BasketItem(models.Model):
    """
    A single line in an IndividualBasket. Points to one SKU in Product and a quantity.
    We never delete these unconditionally—if a user pulls out, we remove this row, and
    trigger a rebuild of SharedCartItem for that base_name.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    basket = models.ForeignKey(
        IndividualBasket,
        on_delete=models.CASCADE,
        related_name='basket_items'
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    added_at = models.DateTimeField(auto_now_add=True)
    can_share = models.BooleanField(default=False)

    class Meta:
        unique_together = ('basket', 'product')

    def __str__(self):
        return f"{self.product.base_name} ({self.product.unit_quantity}{self.product.unit_label}) ×{self.quantity} in {self.basket.name}"

    @property
    def total_price(self):
        """
        Return price × quantity, but if either is None (e.g. in a brand-new inline form),
        return Decimal('0.00') instead of erroring.
        """
        if self.unit_price is None or self.quantity is None:
            return Decimal('0.00')
        return self.unit_price * self.quantity


    def save(self, *args, **kwargs):
        # If unit_price not provided, default to product.base_price
        if not self.unit_price:
            self.unit_price = self.product.base_price
        super().save(*args, **kwargs)