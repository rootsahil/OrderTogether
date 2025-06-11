from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from .models import SharedCart, BasketItem, Product

def get_suggestion_on_quantity_increase(shared_cart_id):
    """
    Generates suggestions with a detailed breakdown within each contributor object,
    matching the requested JSON format.

    - The top level summarizes the entire product group (e.g., all "Eggs").
    - Each suggested bulk item lists its contributors.
    - Each contributor object contains its specific original cost, new cost, and savings.
    """
    try:
        shared_cart = SharedCart.objects.get(id=shared_cart_id)
    except SharedCart.DoesNotExist:
        return []

    all_items = BasketItem.objects.filter(
        basket__shared_cart=shared_cart, can_share=True, product__isnull=False
    ).select_related('product', 'basket__user').order_by('added_at')

    product_groups = defaultdict(list)
    for item in all_items:
        key = (item.product.base_name, item.product.unit_label)
        product_groups[key].append(item)

    final_suggestions = []

    for (base_name, unit_label), items_in_group in product_groups.items():
        if not items_in_group:
            continue

        original_total_cost = sum(item.total_price for item in items_in_group)
        total_units = sum(item.quantity * item.product.unit_quantity for item in items_in_group)

        available_skus = Product.objects.filter(
            base_name=base_name, unit_label=unit_label, is_active=True
        ).order_by('-unit_quantity')

        if not available_skus:
            continue

        # Part 1: Determine Target Combination
        remaining_units_for_calc = total_units
        target_combination = []
        for sku in available_skus:
            if sku.unit_quantity > 0 and remaining_units_for_calc >= sku.unit_quantity:
                quantity_of_sku = remaining_units_for_calc // sku.unit_quantity
                target_combination.append({'sku': sku, 'quantity': quantity_of_sku})
                remaining_units_for_calc -= quantity_of_sku * sku.unit_quantity
        
        if remaining_units_for_calc != 0:
            continue
        
        # Part 2: Attribute items and build the detailed contributor list
        item_idx = 0
        units_left_in_current_item = items_in_group[0].quantity * items_in_group[0].product.unit_quantity
        
        suggested_bulk_items = []
        new_total_cost_accumulator = Decimal('0.00')

        for target in target_combination:
            new_sku = target['sku']
            # Create a separate object for each instance of the bulk SKU
            for _ in range(target['quantity']):
                units_needed = new_sku.unit_quantity
                
                bulk_item_breakdown = {
                    'bulk_product_name': str(new_sku),
                    'product_id': new_sku.id,
                    'quantity': 1, # Each object represents a single bulk item
                    'contributors': []
                }
                
                while units_needed > 0 and item_idx < len(items_in_group):
                    original_item = items_in_group[item_idx]
                    units_to_take = min(units_needed, units_left_in_current_item)

                    # --- Part 3: Per-Contributor Calculation (The Core Logic) ---
                    share = Decimal(units_to_take) / new_sku.unit_quantity
                    
                    original_cost_of_contribution = (Decimal(units_to_take) / original_item.product.unit_quantity) * original_item.unit_price

                    new_cost_of_contribution = Decimal('0.00')
                    if new_sku.unit_quantity > original_item.product.unit_quantity:
                        new_cost_of_contribution = share * new_sku.base_price
                    else:
                        new_cost_of_contribution = original_cost_of_contribution

                    new_total_cost_accumulator += new_cost_of_contribution
                    
                    contributor_data = {
                        "user": original_item.basket.user.username if original_item.basket.user else "Anonymous",
                        "original_basket_item_id": original_item.id,
                        "original_product_name": str(original_item.product),
                        "units_contributed":  units_to_take / original_item.product.unit_quantity, 
                        "share": share, # Format share as a fraction string
                        "original_cost": original_cost_of_contribution.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
                        "new_cost": new_cost_of_contribution.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
                        "savings": (original_cost_of_contribution - new_cost_of_contribution).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                    }
                    bulk_item_breakdown['contributors'].append(contributor_data)
                    
                    units_needed -= units_to_take
                    units_left_in_current_item -= units_to_take
                    if units_left_in_current_item == 0:
                        item_idx += 1
                        if item_idx < len(items_in_group):
                            units_left_in_current_item = items_in_group[item_idx].quantity * items_in_group[item_idx].product.unit_quantity
                
                suggested_bulk_items.append(bulk_item_breakdown)

        if new_total_cost_accumulator >= original_total_cost:
            continue
        
        # Part 4: Final Assembly
        final_suggestions.append({
            'base_name': base_name,
            'original_total_cost': original_total_cost.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'new_total_cost': new_total_cost_accumulator.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'total_savings': (original_total_cost - new_total_cost_accumulator).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'suggested_bulk_items': suggested_bulk_items
        })

    return final_suggestions