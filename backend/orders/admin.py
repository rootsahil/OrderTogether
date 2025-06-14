from django.contrib import admin
from .models import Product, Offer, Order, IndividualBasket, BasketItem, OrderItem

class BasketItemInline(admin.TabularInline):
    model = BasketItem
    extra = 1

@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ('name', 'offer_type', 'is_active')
    filter_horizontal = ('products',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('base_name', 'unit_quantity', 'unit_label', 'base_price', 'is_active')
    search_fields = ('base_name',)

@admin.register(IndividualBasket)
class IndividualBasketAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'order')
    inlines = [BasketItemInline]

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'kitchen', 'delivery_at', 'is_active')
    list_filter = ('kitchen', 'is_active')

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'unit_price')
    list_filter = ('order',)