# group_carts/admin.py
from django.contrib import admin
from .models import (
    Product, IndividualShoppingList, ShoppingListItem, SharedCart, SharedCartItem
)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('base_name', 'base_price', 'unit_label', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title',)
    list_editable = ('is_active',)

class ShoppingListItemInline(admin.TabularInline):
    model = ShoppingListItem
    extra = 0
    readonly_fields = ('total_price',)

<<<<<<< HEAD
@admin.register(IndividualBasket)
class IndividualBasketAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'total_amount', 'items', 'item_count', 'is_active', 'id')
=======
@admin.register(IndividualShoppingList)
class IndividualShoppingListAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'total_amount', 'items', 'item_count', 'is_active')
>>>>>>> ed1b9f508aadbcbfd4e5e0a8a3bf8f8974c5b8c4
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', )
    inlines = [ShoppingListItemInline]

@admin.register(ShoppingListItem)
class ShoppingListItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'shopping_list', 'quantity', 'unit_price', 'total_price', 'can_share', 'added_at')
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
