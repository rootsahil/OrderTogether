from decimal import Decimal
from django.db import transaction
from group_carts.models import Product, BasketItem, SharedCartItem
from collections import defaultdict
from django.db.models import Q

def rebuild_shared_items_for_base(shared_cart, base_name):
    """
    Recompute which SharedCartItem(s) are needed for `base_name` in `shared_cart`.
    Assumes all SKUs use countable units (e.g., kg, piece), and skips weight conversion.
    """

    # 1. Collect all shareable BasketItems for this base_name
    all_bis = BasketItem.objects.filter(
        basket__shared_cart=shared_cart,
        product__base_name=base_name,
        can_share=True
    ).select_related('product')

    # 2. Sum total quantity in units
    total_units = Decimal('0')
    for bi in all_bis:
        unit_qty = bi.product.unit_quantity
        qty = Decimal(bi.quantity)
        total_units += unit_qty * qty

    if total_units == 0:
        SharedCartItem.objects.filter(
            shared_cart=shared_cart,
            product__base_name=base_name
        ).delete()
        return

    # 3. Find all active SKUs for this base_name, sorted largest unit_quantity first
    sku_list = list(
        Product.objects
        .filter(base_name=base_name, is_active=True)
        .order_by('-unit_quantity')
    )

    # 4. Greedy decomposition of total_units into SKUs
    remainder = total_units
    decomposition = []  # List of (Product, count)

    for sku in sku_list:
        sku_unit = sku.unit_quantity
        if remainder < sku_unit:
            continue
        count = int(remainder // sku_unit)
        if count > 0:
            decomposition.append((sku, count))
            remainder -= sku_unit * count
        if remainder == 0:
            break

    # If there's still a remainder, add 1 smallest SKU
    if remainder > 0 and sku_list:
        decomposition.append((sku_list[-1], 1))

    # 5. Delete old and insert new SharedCartItems
    with transaction.atomic():
        SharedCartItem.objects.filter(
            shared_cart=shared_cart,
            product__base_name=base_name
        ).delete()

        for sku, count in decomposition:
            SharedCartItem.objects.create(
                shared_cart=shared_cart,
                product=sku,
                quantity=Decimal(count),
                unit_price=sku.base_price
            )
# def rebuild_shared_items_for_base(shared_cart, base_name):
#     """
#     Recompute exactly which SharedCartItem(s) are needed for `base_name`
#     in `shared_cart`. This function:
#       1. Aggregates all BasketItem rows for that base_name → total_grams.
#       2. Finds all SKUs in Product for base_name (with can_share=True), sorted largest→smallest.
#       3. Decomposes total_grams into a combination of those SKUs (greedy).
#       4. Deletes old SharedCartItem rows for base_name and recreates new ones in a single transaction.
#     """
#     # 1) Collect all BasketItems for this shared_cart & base_name that are shareable
#     all_bis = BasketItem.objects.filter(
#         basket__shared_cart=shared_cart,
#         product__base_name=base_name,
#         can_share=True
#     )

#     # 2) Sum up total grams
#     total_grams = Decimal('0')
#     for bi in all_bis:
#         prod = bi.product
#         qty = Decimal(bi.quantity)
#         if prod.unit_label == 'g':
#             total_grams += prod.unit_quantity * qty
#         elif prod.unit_label == 'kg':
#             total_grams += (prod.unit_quantity * Decimal('1000')) * qty
#         else:
#             # Skip non‐weight units
#             continue

#     # If nothing shareable remains, simply delete any old SharedCartItem rows and return
#     if total_grams == 0:
#         SharedCartItem.objects.filter(
#             shared_cart=shared_cart,
#             product__base_name=base_name
#         ).delete()
#         return

#     # 3) Find all active SKUs for this base_name, convert to grams_per_unit, and sort descending
#     skus = Product.objects.filter(
#         base_name=base_name,
#         # can_share=True,
#         is_active=True
#     )
#     sku_list = []
#     for sku in skus:
#         if sku.unit_label == 'kg':
#             grams_per_unit = sku.unit_quantity * Decimal('1000')
#         elif sku.unit_label == 'g':
#             grams_per_unit = sku.unit_quantity
#         else:
#             # Skip any non‐weight SKU in this decomposition
#             continue
#         sku_list.append((grams_per_unit, sku))

#     # Sort by grams_per_unit, largest first
#     sku_list.sort(key=lambda x: x[0], reverse=True)

#     # 4) Greedy decomposition of total_grams into (sku, count)
#     remainder = total_grams
#     decomposition = []  # List[ (Product sku, int count) ]
#     for grams_per_unit, sku in sku_list:
#         if remainder < grams_per_unit:
#             continue
#         count = int(remainder // grams_per_unit)
#         if count > 0:
#             decomposition.append((sku, count))
#             remainder -= grams_per_unit * count
#         if remainder == 0:
#             break

#     # If there is any leftover < smallest SKU, force one more of the smallest SKU
#     if remainder > 0 and sku_list:
#         smallest_sku = sku_list[-1][1]
#         decomposition.append((smallest_sku, 1))

#     # 5) In one transaction, delete old and create new SharedCartItem rows
#     with transaction.atomic():
#         SharedCartItem.objects.filter(
#             shared_cart=shared_cart,
#             product__base_name=base_name
#         ).delete()

#         for sku, cnt in decomposition:
#             SharedCartItem.objects.create(
#                 shared_cart=shared_cart,
#                 product=sku,
#                 quantity=Decimal(cnt),
#                 unit_price=sku.base_price
#             )


def get_checkout_lines_for_shared_cart(shared_cart):
    """
    Returns two querysets:
      1) shared_qs   → all SharedCartItem for this cart (these are the bulk lines to order)
      2) leftover_bis → all BasketItem whose product.base_name is NOT covered by any SharedCartItem

    Use this at checkout so that you only send the “combined” lines plus any unaggregated items.
    """
    # 1) Which base_names have SharedCartItem rows?
    covered_base_names = SharedCartItem.objects.filter(
        shared_cart=shared_cart
    ).values_list('product__base_name', flat=True)

    # 2) All SharedCartItem rows (must send these to fulfillment):
    shared_qs = SharedCartItem.objects.filter(shared_cart=shared_cart)

    # 3) All BasketItem rows in this cart whose product.base_name is not in covered_base_names
    leftover_bis = BasketItem.objects.filter(
        basket__sharedCart=shared_cart
    ).exclude(
        product__base_name__in=covered_base_names
    )

    return shared_qs, leftover_bis


# group_carts/utils.py

from django.db.models import Sum, F, DecimalField
    
def get_grouped_buy_suggestions_for_user(shared_cart, basket_id):
    """
      • Find each (base_name, unit_label) where a bulk SKU exists and is cheaper than group‐normal.
      • Compute this user’s own units, normal cost, share of bulk cost, and user savings.
    Returns a list of dicts with:
      - base_name
      - unit_label
      - total_units
      - normal_cost         # group’s normal cost
      - bulk_sku_id
      - bulk_sku_name
      - bulk_cost
      ––– plus user‐specific:
      - user_units
      - user_normal_cost
      - user_share_of_bulk_cost
      - user_savings
      - user_lines
    """
    
    groups = defaultdict(lambda: {
        'ids': [],
        'total_units': Decimal(0),
        'normal_cost': Decimal(0)
    })

    # More efficient - single database query
    shareable_items = BasketItem.objects.filter(
        Q(basket__shared_cart=shared_cart) | Q(basket__id=basket_id),
        can_share=True
    ).select_related('product').distinct()
    print("Cart with user:", shareable_items)
    # Sum total units and normal cost
    for item in shareable_items:
        key = (item.product.base_name, item.product.unit_label)
        groups[key]['ids'].append(item.id)
        groups[key]['total_units'] += item.quantity * item.product.unit_quantity
        groups[key]['normal_cost'] += item.unit_price * item.quantity



    suggestions = []
    # Product group eg Egg, Milk, etc.
    for (base_name, unit_label), group in groups.items():
        total_units = group['total_units'] or Decimal('0')
        normal_cost = group['normal_cost'] or Decimal('0.00')
        basket_item_ids = group['ids']
        print(f"Processing group: {base_name}, total_units: {total_units}, normal_cost: {normal_cost}")
        # Skip if no “units” in group
        if total_units == 0:
            continue

        # 3) Look for exact‐match “bulk” SKU: unit_quantity == total_units
        try:
            bulk_sku = Product.objects.get(
                base_name=base_name,
                unit_quantity=total_units,
                is_active=True
            )
            print(f"Found bulk SKU: {bulk_sku}")
        except Product.DoesNotExist:
            print("No bulk purchase found.")
            continue

        bulk_cost = bulk_sku.base_price

        # If bulk is NOT cheaper than the sum of individual lines, skip
        if normal_cost <= bulk_cost:
            print("No cheaper order found")
            continue
        rows = (
            shareable_items
            .filter(
                product__base_name=base_name,
                product__unit_label=unit_label,
            )
            .exclude(basket_id=basket_id)                      # skip the caller’s basket
            .select_related('basket__user')                    # 1 SQL join instead of N
            .values_list('basket_id', 'basket__user__username')
            .distinct()                                        # in case multiple items per basket
            .order_by('basket_id')                             # deterministic ordering
        )

        # rows is a list of tuples → [(UUID1, "alex"), (UUID2, "kelly"), …]
        if rows:
            basket_ids, usernames = zip(*rows)                # two parallel tuples
            basket_ids   = list(basket_ids)
            usernames    = list(usernames)
        else:
            basket_ids, usernames = [], []
        # basket_ids = list(
        #     shareable_items
        #     .filter(
        #         product__base_name=base_name,
        #         product__unit_label=unit_label,)
        #     .exclude(basket_id=basket_id)
        #     .values_list('basket_id', 'basket__user__username')   
        #     # .values_list('basket_id', flat=True)
        # )
        # 4) Pull out this user’s own shareable lines in that group
        user_bis = shareable_items.filter(
            basket_id=basket_id,
            product__unit_label=unit_label,
            product__base_name=base_name,
        )
        
        print (f"User basket items: {user_bis}")

        # Compute this user’s total “units” and “normal cost”
        user_units = Decimal('0')
        user_normal_cost = Decimal('0.00')
        user_lines = []

        for bi in user_bis:
            pu = bi.product.unit_quantity
            units_here = Decimal(bi.quantity) * Decimal(pu)
            user_units += units_here
            user_normal_cost += (bi.unit_price * bi.quantity)

            user_lines.append({
                'basket_item_id' : bi.id,
                'product_id'     : bi.product.id,
                'product_name'   : str(bi.product),
                'quantity'       : bi.quantity,
                'subtotal'       : bi.total_price,
            })

        # If this user had nothing in that group, skip
        if user_units == 0:
            print(f"User did not purchase {group}")
            continue

        # 5) Compute this user’s share of the bulk cost:
        share_of_bulk_cost = (user_units / total_units) * bulk_cost
        user_savings = user_normal_cost - share_of_bulk_cost

        suggestions.append({
            'base_name'             : base_name,
            'unit_label'            : unit_label,
            'total_units'           : total_units,
            'normal_cost'           : normal_cost,
            'bulk_sku_id'           : bulk_sku.id,
            'bulk_sku_name'         : str(bulk_sku),
            'bulk_cost'             : bulk_cost,

            # ── user‐specific fields ─────────────────────────────────────────────────
            'user_units'            : user_units,
            'user_normal_cost'      : user_normal_cost,
            'user_share_of_bulk_cost': share_of_bulk_cost.quantize(Decimal('0.01')),
            'user_savings'          : user_savings.quantize(Decimal('0.01')),
            'user_basket_items'     : user_lines,
            'sharer_basket_id'      : basket_ids, 
            'sharer_usernames'      : usernames,
            'other_basket_items'    : basket_item_ids, 
            'user_basket_id'        : basket_id,
        })

    return suggestions
