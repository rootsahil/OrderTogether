from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from .models import SharedCart, BasketItem, Product

def get_suggestion_on_quantity_increase(shared_cart_id):
    """
    Generates suggestions with inverted structure - each suggested_bulk_item represents
    an original basket item and shows all bulk products it contributes to.
    """
    try:
        shared_cart = SharedCart.objects.get(id=shared_cart_id)
    except SharedCart.DoesNotExist:
        return []

    all_items = BasketItem.objects.filter(
        basket__shared_cart=shared_cart, can_share=True, product__isnull=False, product__offer=None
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
        
        # Part 2: Build contribution mapping - track what each basket item contributes to
        item_idx = 0
        units_left_in_current_item = items_in_group[0].quantity * items_in_group[0].product.unit_quantity
        
        # Dictionary to store contributions for each original basket item
        basket_item_contributions = defaultdict(list)
        new_total_cost_accumulator = Decimal('0.00')

        for target in target_combination:
            new_sku = target['sku']
            # Process each instance of the bulk SKU
            for bulk_instance in range(target['quantity']):
                units_needed = new_sku.unit_quantity
                
                while units_needed > 0 and item_idx < len(items_in_group):
                    original_item = items_in_group[item_idx]
                    units_to_take = min(units_needed, units_left_in_current_item)

                    # Calculate contribution details
                    share = Decimal(units_to_take) / new_sku.unit_quantity
                    units_contributed = (Decimal(units_to_take) / original_item.product.unit_quantity)
                    original_cost_of_contribution = units_contributed * original_item.unit_price
                    
                    new_cost_of_contribution = share * new_sku.base_price
                    # new_cost_of_contribution = Decimal('0.00')
                    # if new_sku.unit_quantity > original_item.product.unit_quantity:
                    #     new_cost_of_contribution = share * new_sku.base_price
                    # else:
                    #     new_cost_of_contribution = original_cost_of_contribution

                    new_total_cost_accumulator += new_cost_of_contribution
                    
                    # Store the contribution for this basket item
                    contribution_data = {
                        "bulk_product_name": str(new_sku),
                        "bulk_product_id": new_sku.id,
                        "bulk_instance": bulk_instance,  # Track which instance of the bulk product
                        "units_contributed": units_contributed,
                        "share": share,
                        "original_cost": original_cost_of_contribution.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
                        "new_cost": new_cost_of_contribution.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
                        "savings": (original_cost_of_contribution - new_cost_of_contribution).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                    }
                    
                    basket_item_contributions[original_item.id].append(contribution_data)
                    
                    units_needed -= units_to_take
                    units_left_in_current_item -= units_to_take
                    if units_left_in_current_item == 0:
                        item_idx += 1
                        if item_idx < len(items_in_group):
                            units_left_in_current_item = items_in_group[item_idx].quantity * items_in_group[item_idx].product.unit_quantity
        print(f"Debug: new_total_cost_accumulator = {new_total_cost_accumulator}")
        print(f"Debug: original_total_cost = {original_total_cost}")
        print(f"Debug: Comparison result = {new_total_cost_accumulator >= original_total_cost}")

        if new_total_cost_accumulator >= original_total_cost:
            continue
        
        # Part 3: Build the inverted structure
        suggested_bulk_items = []
        
        for item in items_in_group:
            if item.id in basket_item_contributions:
                # Clean up contributions - remove bulk_instance as it's not needed in final output
                contributions = []
                for contrib in basket_item_contributions[item.id]:
                    clean_contrib = {
                        "bulk_product_name": contrib["bulk_product_name"],
                        "bulk_product_id": contrib["bulk_product_id"],
                        "units_contributed": contrib["units_contributed"],
                        "share": contrib["share"],
                        "original_cost": contrib["original_cost"],
                        "new_cost": contrib["new_cost"],
                        "savings": contrib["savings"]
                    }
                    contributions.append(clean_contrib)
                
                basket_item_data = {
                    "original_basket_item_id": item.id,
                    "original_product_name": str(item.product),
                    "quantity": item.quantity,
                    "user": item.basket.user.username if item.basket.user else "Anonymous",
                    "contributions": contributions
                }
                suggested_bulk_items.append(basket_item_data)
        
        # Part 4: Final Assembly
        final_suggestions.append({
            'base_name': base_name,
            'original_total_cost': original_total_cost.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'new_total_cost': new_total_cost_accumulator.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'total_savings': (original_total_cost - new_total_cost_accumulator).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'suggested_bulk_items': suggested_bulk_items
        })

    return final_suggestions