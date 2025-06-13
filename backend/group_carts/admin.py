# group_carts/admin.py
from django.contrib import admin
from .models import (
    Product, IndividualBasket, BasketItem, SharedCart, SharedCartItem
)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('base_name', 'base_price', 'image_url', 'unit_label', 'is_active', 'category', 'offer')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title',)
    list_editable = ('is_active',)

class BasketItemInline(admin.TabularInline):
    model = BasketItem
    extra = 0
    readonly_fields = ('total_price',)

@admin.register(IndividualBasket)
class IndividualBasketAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'total_amount', 'items', 'item_count', 'is_active', 'id')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', )
    inlines = [BasketItemInline]

@admin.register(BasketItem)
class BasketItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'basket', 'quantity', 'unit_price', 'total_price', 'can_share', 'added_at')
    list_filter = ('added_at',)
    search_fields = ('product__title',)

@admin.register(SharedCart)
class SharedCartAdmin(admin.ModelAdmin):
    list_display = ('delivery_at', 'order_at', 'total_amount', 'has_free_delivery', 'id')
    list_filter = ('order_at', 'is_active',)
    search_fields = ('name', )

@admin.register(SharedCartItem)
class SharedCartItemAdmin(admin.ModelAdmin):
    list_display = ('shared_cart', 'product', 'quantity', 'unit_price', 'created_at')
    list_filter = ('shared_cart', 'product')
    search_fields = ('product__base_name',)
  
    # search_fields = ('delivery_at' )
