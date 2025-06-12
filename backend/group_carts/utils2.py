from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from .models import SharedCart, BasketItem, Product
from itertools import combinations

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

        # --- Get details of the original items ---
        original_total_cost = sum(item.total_price for item in items_in_group)
        total_units = sum(item.quantity * item.product.unit_quantity for item in items_in_group)
        
        # Create a "signature" of the original items to check against the suggestion
        original_sku_quantities = defaultdict(int)
        for item in items_in_group:
            original_sku_quantities[item.product.id] += item.quantity

        available_skus = Product.objects.filter(
            base_name=base_name, unit_label=unit_label, is_active=True
        ).order_by('-unit_quantity')

        if not available_skus:
            continue

        # Part 1: Determine Target Combination using a greedy algorithm
        remaining_units_for_calc = total_units
        target_combination = []
        suggested_sku_quantities = defaultdict(int)
        
        for sku in available_skus:
            if sku.unit_quantity > 0 and remaining_units_for_calc >= sku.unit_quantity:
                quantity_of_sku = remaining_units_for_calc // sku.unit_quantity
                target_combination.append({'sku': sku, 'quantity': quantity_of_sku})
                suggested_sku_quantities[sku.id] += quantity_of_sku
                remaining_units_for_calc -= quantity_of_sku * sku.unit_quantity
        
        # If we couldn't create an exact combination, this isn't a valid suggestion
        if remaining_units_for_calc != 0:
            continue
        
        # --- ⭐️ KEY MODIFICATION: VALIDATE THE SUGGESTION ---
        # If the suggested combination of SKUs is the same as the original,
        # there's no improvement. Skip to the next product group.
        if original_sku_quantities == suggested_sku_quantities:
            continue
        
        # Also, perform a quick cost check before detailed calculations.
        # This is an existing check in your code, but it's good to keep.
        potential_new_cost = sum(
            target['sku'].base_price * target['quantity'] for target in target_combination
        )
        if potential_new_cost >= original_total_cost:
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


def get_suggestions_and_breakdown_old(shared_cart_id):
    """
    A single, efficient function that first generates potential bulk-buy suggestions
    and then immediately formats them into an item-centric breakdown suitable for the frontend.
    This version uses a stable, sequential distribution logic with fixes for JSON serialization.
    """
    try:
        shared_cart = SharedCart.objects.get(id=shared_cart_id)
    except SharedCart.DoesNotExist:
        return {} # Return an empty dict if cart not found

    all_items = BasketItem.objects.filter(
        basket__shared_cart=shared_cart, can_share=True, product__isnull=False
    ).select_related('product', 'basket__user').order_by('added_at')

    product_groups = defaultdict(list)
    for item in all_items:
        key = (item.product.base_name, item.product.unit_label)
        product_groups[key].append(item)

    raw_suggestions = [] # This will hold the intermediate suggestion data

    for (base_name, unit_label), items_in_group in product_groups.items():
        if not items_in_group:
            continue

        original_total_cost = sum(item.total_price for item in items_in_group)
        total_units = sum(item.quantity * item.product.unit_quantity for item in items_in_group)

        original_sku_quantities = defaultdict(int)
        for item in items_in_group:
            original_sku_quantities[item.product.id] += item.quantity
        
        available_skus = Product.objects.filter(
            base_name=base_name, unit_label=unit_label, is_active=True
        ).order_by('-unit_quantity')

        if not available_skus:
            continue

        remaining_units_for_calc = total_units
        target_combination = []
        suggested_sku_quantities = defaultdict(int)
        new_total_cost_accumulator = Decimal('0.00')

        for sku in available_skus:
            if sku.unit_quantity > 0 and remaining_units_for_calc >= sku.unit_quantity:
                quantity_of_sku = remaining_units_for_calc // sku.unit_quantity
                if quantity_of_sku > 0:
                    target_combination.append({'sku': sku, 'quantity': quantity_of_sku})
                    suggested_sku_quantities[sku.id] += quantity_of_sku
                    # Accumulate cost here for the final check
                    new_total_cost_accumulator += sku.base_price * quantity_of_sku 
                    remaining_units_for_calc -= quantity_of_sku * sku.unit_quantity

        if remaining_units_for_calc != 0:
            continue

        if original_sku_quantities == suggested_sku_quantities:
            continue
        
        # FINAL CHECK: Ensure the new combination is actually cheaper.
        if new_total_cost_accumulator >= original_total_cost:
            continue

        # If all checks pass, build the detailed suggestion
        item_idx = 0
        units_left_in_current_item = items_in_group[0].quantity * items_in_group[0].product.unit_quantity
        
        suggested_bulk_items = []
        
        for target in target_combination:
            new_sku = target['sku']
            for _ in range(target['quantity']):
                units_needed = new_sku.unit_quantity
                
                bulk_item_breakdown = {
                    'bulk_product_name': str(new_sku),
                    'product_id': str(new_sku.id), # FIX: Convert UUID to string
                    'quantity': 1,
                    'contributors': []
                }
                
                while units_needed > 0 and item_idx < len(items_in_group):
                    original_item = items_in_group[item_idx]
                    units_to_take = min(units_needed, units_left_in_current_item)

                    share = Decimal(units_to_take) / new_sku.unit_quantity
                    original_cost_of_contribution = (Decimal(units_to_take) / original_item.product.unit_quantity) * original_item.unit_price
                    new_cost_of_contribution = share * new_sku.base_price
                    
                    contributor_data = {
                        # FIX: Convert all UUIDs to strings for JSON safety
                        "user_id": str(original_item.basket.user.id) if original_item.basket.user else None,
                        "user": original_item.basket.user.username if original_item.basket.user else "Anonymous",
                        "original_basket_item_id": str(original_item.id),
                        "original_product_name": str(original_item.product),
                        "units_contributed":  float(units_to_take / original_item.product.unit_quantity),
                        "share": float(share),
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
        
        raw_suggestions.append({
            'base_name': base_name,
            'suggested_bulk_items': suggested_bulk_items
        })
    
    # --- Part 2: Format the final breakdown (stable version) ---
    breakdown = defaultdict(list)

    for group in raw_suggestions:
        for bulk_item in group.get('suggested_bulk_items', []):
            all_contributors_in_bulk_item = bulk_item.get('contributors', [])
            for i, contributor in enumerate(all_contributors_in_bulk_item):
                # FIX: Key is already a string from contributor_data
                original_item_id = contributor.get('original_basket_item_id')
                if not original_item_id:
                    continue

                other_sharers = [p for j, p in enumerate(all_contributors_in_bulk_item) if i != j]

                share_details = {
                    "bulk_buy_product_name": bulk_item.get('bulk_product_name'),
                    "bulk_buy_product_id": str(bulk_item.get('product_id')), # Ensure string
                    "contributing_user": contributor.get('user'),
                    "contributing_user_id": str(contributor.get('user_id')) if contributor.get('user_id') else None,
                    "original_product_name": contributor.get('original_product_name'),
                    "new_cost_for_share": contributor.get('new_cost'),
                    "savings_for_share": contributor.get('savings'),
                    "share_proportion": contributor.get('share'),
                    "units_contributed": contributor.get('units_contributed'),
                    "sharing_with": [
                        {
                            "user": other.get('user'),
                            "user_id": str(other.get('user_id')) if other.get('user_id') else None,
                            "units_contributed": other.get('units_contributed'),
                            "original_product_name": other.get('original_product_name'),
                        } for other in other_sharers
                    ]
                }
                breakdown[original_item_id].append(share_details)

    return dict(breakdown)

def get_suggestions_and_breakdown_old2(shared_cart_id):
    """
    Generate bulk-buy suggestions and return a breakdown keyed by original basket_item_id.
    Fixed to allocate per SKU type, reset pointers, and aggregate contributions.
    """
    try:
        shared_cart = SharedCart.objects.get(id=shared_cart_id)
    except SharedCart.DoesNotExist:
        return {}

    # Fetch all shareable items in the cart
    all_items = list(BasketItem.objects.filter(
        basket__shared_cart=shared_cart,
        can_share=True,
        product__isnull=False
    ).select_related('product', 'basket__user').order_by('added_at'))

    # Group by product identity
    from collections import defaultdict
    product_groups = defaultdict(list)
    for item in all_items:
        key = (item.product.base_name, item.product.unit_label)
        product_groups[key].append(item)

    final_breakdown = defaultdict(list)

    for (base_name, unit_label), items in product_groups.items():
        # Compute total existing cost and total atomic units (e.g. eggs)
        original_total_cost = sum(i.total_price for i in items)
        total_units = sum(i.quantity * i.product.unit_quantity for i in items)

        # Map of original_item_id -> unit_price and user info
        originals = []
        for i in items:
            originals.append({
                'item': i,
                'units_available': i.quantity * i.product.unit_quantity,
                'unit_price': i.unit_price,
            })

        # Find all active SKUs for this product, descending by pack size
        skus = list(Product.objects.filter(
            base_name=base_name,
            unit_label=unit_label,
            is_active=True
        ).order_by('-unit_quantity'))
        if not skus:
            continue

        # Determine cheapest combination that exactly matches total_units
        remaining = total_units
        suggestion = []  # list of (sku, count)
        for sku in skus:
            if sku.unit_quantity <= 0:
                continue
            count = remaining // sku.unit_quantity
            if count:
                suggestion.append((sku, count))
                remaining -= count * sku.unit_quantity
        if remaining != 0:
            # can't match exactly, skip
            continue

        # compute new cost
        new_cost = sum(sku.base_price * cnt for sku, cnt in suggestion)
        if new_cost >= original_total_cost:
            continue

        # Now allocate each SKU type separately
        for sku, count in suggestion:
            # total units to allocate for this SKU type
            units_needed = count * sku.unit_quantity
            # clone originals pointers
            ptrs = [dict(o) for o in originals]

            # accumulate per-original contributions
            contrib_map = defaultdict(lambda: {'units': 0, 'cost_old': Decimal('0.00')})
            idx = 0
            while units_needed > 0 and idx < len(ptrs):
                o = ptrs[idx]
                take = min(o['units_available'], units_needed)
                if take > 0:
                    share = Decimal(take) / (sku.unit_quantity * count)
                    cost_old = (Decimal(take) / o['item'].product.unit_quantity) * o['unit_price']
                    contrib = contrib_map[o['item'].id]
                    contrib['units'] += take
                    contrib['cost_old'] += cost_old
                    # decrement
                    o['units_available'] -= take
                    units_needed -= take
                if o['units_available'] == 0:
                    idx += 1
            if units_needed != 0:
                # should not happen if earlier partition matched
                continue

            # build one breakdown entry per SKU type
            contributors = []
            for orig_id, data in contrib_map.items():
                item_obj = next(i for i in items if str(i.id) == str(orig_id))
                units = data['units']
                portion = Decimal(units) / sku.unit_quantity
                cost_new = portion * sku.base_price
                contributors.append({
                    'user_id': str(item_obj.basket.user.id) if item_obj.basket.user else None,
                    'user': item_obj.basket.user.username if item_obj.basket.user else 'Anonymous',
                    'original_basket_item_id': str(item_obj.id),
                    'original_product_name': str(item_obj.product),
                    'units_contributed': float(units / item_obj.product.unit_quantity),
                    'share': float(portion),
                    'original_cost': float(data['cost_old'].quantize(Decimal('0.01'))),
                    'new_cost': float(cost_new.quantize(Decimal('0.01'))),
                    'savings': float((data['cost_old'] - cost_new).quantize(Decimal('0.01')))
                })

            # Attach the breakdown to each original
            for c in contributors:
                orig_id = c['original_basket_item_id']
                final_breakdown[orig_id].append({
                    'bulk_buy_product_name': str(sku),
                    'bulk_buy_product_id': str(sku.id),
                    'quantity': count,
                    'contributors': contributors  # list of all in this SKU type
                })

    return dict(final_breakdown)

def get_suggestions_and_breakdown_old_3(shared_cart_id):
    cart = SharedCart.objects.get(id=shared_cart_id)
    items = list(
        BasketItem.objects
          .filter(basket__shared_cart=cart, can_share=True, product__isnull=False, product__offer__isnull=True)
          .select_related('product','basket__user')
    )

    groups = defaultdict(list)
    for itm in items:
        groups[(itm.product.base_name, itm.product.unit_label)].append(itm)

    result = defaultdict(list)

    for (base, label), its in groups.items():
        total_units = sum(i.quantity * i.product.unit_quantity for i in its)
        users = {i.basket.user.id for i in its if i.basket.user}
        if len(users) < 2:
            continue

        # find all SKUs up to total_units
        all_skus = list(Product.objects.filter(
            base_name=base, unit_label=label, is_active=True, unit_quantity__lte=total_units
        ).order_by('-unit_quantity'))

        best = None
        for sku in all_skus:
            target = sku.unit_quantity
            # build flat list of (item, units)
            flat = [(itm, itm.quantity * itm.product.unit_quantity) for itm in its if itm.quantity * itm.product.unit_quantity <= target]

            # try every subset of size ≥2
            for r in range(2, len(flat)+1):
                for combo in combinations(flat, r):
                    units_sum = sum(u for _,u in combo)
                    if units_sum != target:
                        continue
                    # old cost
                    old_cost = sum(
                        (Decimal(u)/itm.product.unit_quantity)*itm.unit_price
                        for itm,u in combo
                    ).quantize(Decimal('0.01'), ROUND_HALF_UP)
                    new_cost = sku.base_price.quantize(Decimal('0.01'), ROUND_HALF_UP)
                    saving  = old_cost - new_cost
                    if saving > 0 and (best is None or saving > best[0]):
                        best = (saving, sku, combo)
                # if you only want the largest SKU, you could break here

        if not best:
            continue

        saving, sku, combo = best
        new_cost = sku.base_price.quantize(Decimal('0.01'), ROUND_HALF_UP)

        contributors = []
        per_user_share = (new_cost / len(combo)).quantize(Decimal('0.01'), ROUND_HALF_UP)
        for itm, units in combo:
            old_c = ((Decimal(units)/itm.product.unit_quantity)*itm.unit_price).quantize(Decimal('0.01'), ROUND_HALF_UP)
            new_c = per_user_share
            svng  = (old_c - new_c).quantize(Decimal('0.01'), ROUND_HALF_UP)

            contributors.append({
                'user':                    itm.basket.user.username,
                'user_id':                 itm.basket.user.id,
                'original_basket_item_id': str(itm.id),
                'units_contributed':       units // itm.product.unit_quantity,
                'share':                   float(1/len(combo)),
                'original_cost':           float(old_c),
                'new_cost':                float(new_c),
                'savings':                 float(svng)
            })

        for itm, _ in combo:
            result[str(itm.id)].append({
                'bulk_buy_product_name': str(sku),
                'bulk_buy_product_id':   str(sku.id),
                'quantity':              1,
                'contributors':          contributors
            })

    return dict(result)

def get_suggestions_and_breakdown(shared_cart_id):
    cart = SharedCart.objects.get(id=shared_cart_id)
    items = list(
        BasketItem.objects
        .filter(basket__shared_cart=cart, can_share=True, product__isnull=False, product__offer__isnull=True)
        .select_related('product','basket__user')
    )
    groups = defaultdict(list)
    for itm in items:
        groups[(itm.product.base_name, itm.product.unit_label)].append(itm)
    
    result = defaultdict(list)
    for (base, label), its in groups.items():
        total_units = sum(i.quantity * i.product.unit_quantity for i in its)
        users = {i.basket.user.id for i in its if i.basket.user}
        if len(users) < 2:
            continue
        
        # find all SKUs up to total_units
        all_skus = list(Product.objects.filter(
            base_name=base, unit_label=label, is_active=True, unit_quantity__lte=total_units
        ).order_by('-unit_quantity'))
        
        best = None
        for sku in all_skus:
            target = sku.unit_quantity
            # build flat list of (item, units)
            flat = [(itm, itm.quantity * itm.product.unit_quantity) for itm in its if itm.quantity * itm.product.unit_quantity <= target]
            
            # try every subset of size ≥2
            for r in range(2, len(flat)+1):
                for combo in combinations(flat, r):
                    units_sum = sum(u for _,u in combo)
                    if units_sum != target:
                        continue
                    
                    # old cost
                    old_cost = sum(
                        (Decimal(u)/itm.product.unit_quantity)*itm.unit_price
                        for itm,u in combo
                    ).quantize(Decimal('0.01'), ROUND_HALF_UP)
                    new_cost = sku.base_price.quantize(Decimal('0.01'), ROUND_HALF_UP)
                    saving = old_cost - new_cost
                    if saving > 0 and (best is None or saving > best[0]):
                        best = (saving, sku, combo)
        
        if not best:
            continue
        
        saving, sku, combo = best
        new_cost = sku.base_price.quantize(Decimal('0.01'), ROUND_HALF_UP)
        
        # Calculate total units to determine proportional shares
        total_units_in_combo = sum(units for _, units in combo)
        
        contributors = []
        for itm, units in combo:
            old_c = ((Decimal(units)/itm.product.unit_quantity)*itm.unit_price).quantize(Decimal('0.01'), ROUND_HALF_UP)
            
            # Calculate proportional share based on units contributed
            share_ratio = Decimal(units) / Decimal(total_units_in_combo)
            new_c = (new_cost * share_ratio).quantize(Decimal('0.01'), ROUND_HALF_UP)
            
            svng = (old_c - new_c).quantize(Decimal('0.01'), ROUND_HALF_UP)
            contributors.append({
                'user': itm.basket.user.username,
                'user_id': itm.basket.user.id,
                'original_basket_item_id': str(itm.id),
                'units_contributed': units // itm.product.unit_quantity,
                'share': float(share_ratio),  # This is now proportional, not equal
                'original_cost': float(old_c),
                'new_cost': float(new_c),
                'savings': float(svng)
            })
        
        # ADD THIS: Include bulk buy product details
        bulk_buy_product_data = {
            'id': str(sku.id),
            'base_name': sku.base_name,
            'unit_quantity': sku.unit_quantity,
            'unit_label': sku.unit_label,
            'image_url': sku.image_url, # Make sure this field exists
            'base_price': float(sku.base_price)
        }
        
        for itm, _ in combo:
            result[str(itm.id)].append({
                'bulk_buy_product_name': str(sku),
                'bulk_buy_product_id': str(sku.id),
                'bulk_buy_product': bulk_buy_product_data, # ADD THIS LINE
                'quantity': 1,
                'contributors': contributors
            })
    
    return dict(result)