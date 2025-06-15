<script>
    import { onMount } from "svelte";
    import { cartId, basketId, userId } from "$lib/stores";
    import { baseURL } from "$lib/constants";
    import { slide } from "svelte/transition";
  
    let userBasketItems = [];
    let otherUserItems = [];
    let basketInfo = null;
    let sharedCartInfo = null;
    let allParticipants = [];
    let otherParticipants = [];
    let suggestionsBreakdown = {};
    let expandedOffers = {}; 
    let expandedBreakdowns = {}; 
    $: {
    otherParticipants = allParticipants.filter((p) => p.id !== $basketId);
    updateParticipantData(cartItems);
    console.log("Current otherParticipants:", otherParticipants);
  }
    $: cartItems = applyDiscountsToCartItems([
    ...userBasketItems,
    ...otherUserItems,
  ]);
    $: userTotal = userBasketItems.reduce(
    (sum, item) => sum + getFinalItemPrice(item),
    0,
  );
  $: userSavings = userBasketItems.reduce(
    (sum, item) => sum + getItemSavings(item),
    0,
  );
  $: userItemCount = userBasketItems.reduce(
    (sum, item) => sum + item.quantity,
    0,
  );
  $: processedParticipants = otherParticipants.map((participant) => {
    const processedItems = participant.items.map((item) => ({
      ...item,
      finalPrice: getFinalItemPrice(item),
      savings: getItemSavings(item),
    }));
    const newTotal = processedItems.reduce(
      (sum, item) => sum + item.finalPrice,
      0,
    );
    const totalSavings = processedItems.reduce(
      (sum, item) => sum + item.savings,
      0,
    );
    return { ...participant, items: processedItems, total: newTotal, totalSavings };
  });
  
  function getSuggestion(item) {
    const arr = suggestionsBreakdown[String(item.id)];
    return arr && arr[0];
  }
  function findItem(productId) {
    return userBasketItems.find((i) => i.product.id === productId);
  }
  function getFinalItemPrice(item) {
    // Calculates the final price for an item based on the pricing hierarchy:
    // 1. Shared Price (if applicable)
    // 2. Discounted Price (if applicable)
    // 3. Regular Price
    if (isShared(item)) {
      return suggestionsBreakdown[String(item.id)].reduce((sum, share) => {
      const me = share.contributors.find(c => c.original_basket_item_id === item.id);
      return sum + (me ? me.new_cost : 0);
    }, 0);
    }
    if (
      item.discounted_unit_price &&
      item.discounted_unit_price < item.unit_price
    ) {
      return item.discounted_unit_price * item.quantity;
    }
    return item.unit_price * item.quantity;
  }

  function getMyContribution(item) {
    const sug = getSuggestion(item);
    return sug && sug.contributors.find(c => c.original_basket_item_id === String(item.id));
  }

  function getItemSavings(item) {
    const originalPrice = getOriginalItemTotalPrice(item);
    const finalPrice = getFinalItemPrice(item);
    return originalPrice - finalPrice;
  }
  function getOriginalItemTotalPrice(item) {
    return item.unit_price * item.quantity;
  }

    function formatPrice(price) {
    if (price === undefined || price === null) return "£0.00";
    return `£${parseFloat(price).toFixed(2)}`;
    }

    function formatUnit(qty, label) {
    const n = Number(qty);
    if (label === 'kg') {
      if (n < 1) {
        const g = Math.round(n * 1000);
        return `${g} g`;
      } else {
        // round to nearest whole
        return `${Math.round(n)} kg`;
      }
    }
    if (label === 'pc') {
      return `${Math.round(n)} pc`;
    }
    // fallback, if you add 'g' as a unit_label later, it'll just show decimals
    return `${n} ${label}`;
  }

  function hasDiscount(item) {
    // An item has a regular discount ONLY if it's NOT part of a share.
    if (isShared(item)) return false;
    return (
      item.discounted_unit_price && item.discounted_unit_price < item.unit_price
    );
  }

  function isShared(item) {
    return suggestionsBreakdown && suggestionsBreakdown[String(item.id)];
  }
  
    async function searchUsers(name) {
    const res = await fetch(`${baseURL}/users/search/?name=${name}`);
    const data = await res.json();
    console.log("Users found:", data);
    return data[0];
  }

  async function getItemsInBasket(basketId) {
    const response = await fetch(`${baseURL}/baskets/${basketId}/items`);
    return await response.json();
  }

  async function createParticipantView(basketId) {
    try {
      // Fetch basket details (to get user name)
      const basketResponse = await fetch(`${baseURL}/baskets/${basketId}`);
      if (!basketResponse.ok) {
        throw new Error(`Failed to fetch basket details for ${basketId}`);
      }
      const basket = await basketResponse.json();
      const userName = basket.user;

      const items = await getItemsInBasket(basketId);

      // Calculate total for this participant's personal items
      const participantTotal = items.reduce((sum, item) => {
        return sum + parseFloat(item.unit_price) * item.quantity;
      }, 0);

      // Add this participant's data to the main 'allParticipants' array
      allParticipants = [
        ...allParticipants,
        {
          name: userName,
          id: basketId,
          items: items,
          total: participantTotal,
        },
      ];
    } catch (error) {
      console.error(`Error creating participant view for ${basketId}:`, error);
    }
  }

  function applyDiscountsToCartItems(cartItems) {
  // Group items by product ID
  const itemsByProduct = {};
  
  cartItems.forEach(item => {
    const productId = item.product.id;
    if (!itemsByProduct[productId]) {
      itemsByProduct[productId] = [];
    }
    itemsByProduct[productId].push(item);
  });

  // Apply discounts for each product group
  Object.keys(itemsByProduct).forEach(productId => {
    const items = itemsByProduct[productId];
    const product = items[0].product;
    
    // Skip if no offer
    if (!product.offer) return;
    
    // Parse offer (e.g., "4 for £3" -> buy 4, pay £3 total)
    const offerMatch = product.offer.match(/(\d+)\s+for\s+£?(\d+(?:\.\d+)?)/);
    if (!offerMatch) return;
    
    const buyQuantity = parseInt(offerMatch[1]);
    const totalPayAmount = parseFloat(offerMatch[2]);
    
    // Group items by user (assuming each item has a user identifier)
    // If items don't have user info, we'll use basket ID as proxy
    const itemsByUser = {};
    items.forEach(item => {
      const userKey = item.basket; // Using basket as user identifier
      if (!itemsByUser[userKey]) {
        itemsByUser[userKey] = [];
      }
      itemsByUser[userKey].push(item);
    });
    
    // Step 1: Apply individual user discounts first
    let processedItems = [];
    let remainingItems = [];
    
    Object.keys(itemsByUser).forEach(userKey => {
      const userItems = itemsByUser[userKey];
      // Sort user's items by earliest added_at
      userItems.sort((a, b) => new Date(a.added_at) - new Date(b.added_at));
      
      const userTotalQty = userItems.reduce((sum, item) => sum + item.quantity, 0);
      const userDiscountSets = Math.floor(userTotalQty / buyQuantity);
      const userDiscountedItems = userDiscountSets * buyQuantity;
      
      if (userDiscountSets > 0) {
        console.log(`\n👤 USER DISCOUNT: ${product.base_name} (User: ${userKey})`);
        console.log(`   User's quantity: ${userTotalQty}`);
        console.log(`   User's discount sets: ${userDiscountSets}`);
        
        // Apply discount to this user's items
        let userProcessedQty = 0;
        userItems.forEach((item, index) => {
          const itemStartPos = userProcessedQty;
          const itemEndPos = userProcessedQty + item.quantity;
          const originalPrice = parseFloat(item.unit_price);
          
          if (itemStartPos >= userDiscountedItems) {
            // No discount for this item
            item.discounted_unit_price = originalPrice;
            remainingItems.push(item);
          } else if (itemEndPos <= userDiscountedItems) {
            // Full discount
            const discountedUnitPrice = totalPayAmount / buyQuantity;
            item.discounted_unit_price = discountedUnitPrice;
            processedItems.push(item);
            
            console.log(`     Item ${index + 1}: Qty ${item.quantity} - INDIVIDUAL DISCOUNT`);
            console.log(`       Before: £${originalPrice.toFixed(2)} each = £${(originalPrice * item.quantity).toFixed(2)} total`);
            console.log(`       After:  £${item.discounted_unit_price.toFixed(2)} each = £${(item.discounted_unit_price * item.quantity).toFixed(2)} total`);
            console.log(`       Saved:  £${((originalPrice - item.discounted_unit_price) * item.quantity).toFixed(2)}`);
          } else {
            // Partial discount
            const discountedQty = userDiscountedItems - itemStartPos;
            const regularQty = item.quantity - discountedQty;
            
            const discountedUnitPrice = totalPayAmount / buyQuantity;
            const totalCost = (discountedQty * discountedUnitPrice) + (regularQty * originalPrice);
            item.discounted_unit_price = totalCost / item.quantity;
            processedItems.push(item);
            
            console.log(`     Item ${index + 1}: Qty ${item.quantity} - PARTIAL INDIVIDUAL DISCOUNT`);
            console.log(`       ${discountedQty} items at £${discountedUnitPrice.toFixed(2)} each = £${(discountedQty * discountedUnitPrice).toFixed(2)}`);
            console.log(`       ${regularQty} items at £${originalPrice.toFixed(2)} each = £${(regularQty * originalPrice).toFixed(2)}`);
            console.log(`       Before: £${originalPrice.toFixed(2)} each = £${(originalPrice * item.quantity).toFixed(2)} total`);
            console.log(`       After:  £${item.discounted_unit_price.toFixed(2)} each = £${(item.discounted_unit_price * item.quantity).toFixed(2)} total`);
            console.log(`       Saved:  £${((originalPrice * item.quantity) - (item.discounted_unit_price * item.quantity)).toFixed(2)}`);
          }
          
          userProcessedQty += item.quantity;
        });
      } else {
        // User doesn't qualify for individual discount, add all items to remaining
        userItems.forEach(item => {
          item.discounted_unit_price = parseFloat(item.unit_price);
          remainingItems.push(item);
        });
      }
    });
    
    // Step 2: Apply shared discounts to remaining items
    if (remainingItems.length > 0) {
      // Sort remaining items by earliest added_at across all users
      remainingItems.sort((a, b) => new Date(a.added_at) - new Date(b.added_at));
      
      const remainingTotalQty = remainingItems.reduce((sum, item) => sum + item.quantity, 0);
      const sharedDiscountSets = Math.floor(remainingTotalQty / buyQuantity);
      const sharedDiscountedItems = sharedDiscountSets * buyQuantity;
      
      if (sharedDiscountSets > 0) {
        console.log(`\n🤝 SHARED DISCOUNT: ${product.base_name}`);
        console.log(`   Remaining quantity: ${remainingTotalQty}`);
        console.log(`   Shared discount sets: ${sharedDiscountSets}`);
        
        let sharedProcessedQty = 0;
        remainingItems.forEach((item, index) => {
          const itemStartPos = sharedProcessedQty;
          const itemEndPos = sharedProcessedQty + item.quantity;
          const originalPrice = parseFloat(item.unit_price);
          
          if (itemStartPos >= sharedDiscountedItems) {
            // No shared discount
            // Price already set to original price above
          } else if (itemEndPos <= sharedDiscountedItems) {
            // Full shared discount
            const discountedUnitPrice = totalPayAmount / buyQuantity;
            item.discounted_unit_price = discountedUnitPrice;
            
            console.log(`     Item ${index + 1}: Qty ${item.quantity} - SHARED DISCOUNT`);
            console.log(`       Before: £${originalPrice.toFixed(2)} each = £${(originalPrice * item.quantity).toFixed(2)} total`);
            console.log(`       After:  £${item.discounted_unit_price.toFixed(2)} each = £${(item.discounted_unit_price * item.quantity).toFixed(2)} total`);
            console.log(`       Saved:  £${((originalPrice - item.discounted_unit_price) * item.quantity).toFixed(2)}`);
          } else {
            // Partial shared discount
            const discountedQty = sharedDiscountedItems - itemStartPos;
            const regularQty = item.quantity - discountedQty;
            
            const discountedUnitPrice = totalPayAmount / buyQuantity;
            const totalCost = (discountedQty * discountedUnitPrice) + (regularQty * originalPrice);
            item.discounted_unit_price = totalCost / item.quantity;
            
            console.log(`     Item ${index + 1}: Qty ${item.quantity} - PARTIAL SHARED DISCOUNT`);
            console.log(`       ${discountedQty} items at £${discountedUnitPrice.toFixed(2)} each = £${(discountedQty * discountedUnitPrice).toFixed(2)}`);
            console.log(`       ${regularQty} items at £${originalPrice.toFixed(2)} each = £${(regularQty * originalPrice).toFixed(2)}`);
            console.log(`       Before: £${originalPrice.toFixed(2)} each = £${(originalPrice * item.quantity).toFixed(2)} total`);
            console.log(`       After:  £${item.discounted_unit_price.toFixed(2)} each = £${(item.discounted_unit_price * item.quantity).toFixed(2)} total`);
            console.log(`       Saved:  £${((originalPrice * item.quantity) - (item.discounted_unit_price * item.quantity)).toFixed(2)}`);
          }
          
          sharedProcessedQty += item.quantity;
        });
      }
    }
    
    // Final summary
    const allProcessedItems = [...processedItems, ...remainingItems];
    if (allProcessedItems.some(item => item.discounted_unit_price !== parseFloat(item.unit_price))) {
      const totalOriginalCost = allProcessedItems.reduce((sum, item) => sum + (parseFloat(item.unit_price) * item.quantity), 0);
      const totalDiscountedCost = allProcessedItems.reduce((sum, item) => sum + (item.discounted_unit_price * item.quantity), 0);
      const totalSavings = totalOriginalCost - totalDiscountedCost;
      
      console.log(`\n📊 FINAL SUMMARY for ${product.base_name}:`);
      console.log(`   Total before discount: £${totalOriginalCost.toFixed(2)}`);
      console.log(`   Total after discount:  £${totalDiscountedCost.toFixed(2)}`);
      console.log(`   Total savings:         £${totalSavings.toFixed(2)}`);
      console.log(`   ✅ All discounts applied successfully!\n`);
    }
  });
  
  return cartItems;
}
    async function fetchUserBasket() {
    if (!$basketId) return;

    try {
      // Fetch user's basket items
      const itemsResponse = await fetch(
        `${baseURL}/baskets/${$basketId}/items`,
      );
      if (!itemsResponse.ok) throw new Error("Failed to fetch basket items");
      userBasketItems = await itemsResponse.json();
      console.log("Users basket", userBasketItems);
      // Fetch basket info
      const basketResponse = await fetch(`${baseURL}/baskets/${$basketId}/`);
      if (!basketResponse.ok) throw new Error("Failed to fetch basket info");
      basketInfo = await basketResponse.json();
    } catch (err) {
      console.error("Error fetching user basket:", err);
      throw err;
    }
  }
  async function fetchSharedCart() {
    console.log("Fetch shared cart");
    if (!$cartId) return;

    try {
      // Fetch shared cart items
      const itemsResponse = await fetch(
        `${baseURL}/shared-carts/${$cartId}/items`,
      );

      if (!itemsResponse.ok)
        throw new Error("Failed to fetch shared cart items");
      otherUserItems = (await itemsResponse.json()).filter(
        (item) => item.basket != $basketId,
      );

      console.log("Other user items cart:", otherUserItems);
      // Fetch shared cart info
      const cartResponse = await fetch(`${baseURL}/shared-carts/${$cartId}/`);
      if (!cartResponse.ok) throw new Error("Failed to fetch shared cart info");
      sharedCartInfo = await cartResponse.json();
    } catch (err) {
      console.error("Error fetching shared cart:", err);
      throw err;
    }
  }
  async function fetchSuggestions() {
    if (!$cartId) return;
    try {
      // This endpoint now returns the item-centric breakdown directly
      const response = await fetch(`${baseURL}/suggestions/check-on-update/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cart_id: $cartId }),
      });

      if (!response.ok) {
        console.error("Suggestion check API call failed:", response.status);
        suggestionsBreakdown = {}; // Clear out old suggestions on failure
        return;
      }
      
      const breakdown = await response.json();
      
      if (breakdown && Object.keys(breakdown).length > 0) {
        suggestionsBreakdown = breakdown;
        console.log("Updated Suggestions Breakdown:", suggestionsBreakdown);
      } else {
        suggestionsBreakdown = {}; // Clear old suggestions if none are found
        console.log("No new suggestions found.");
      }
    } catch (error) {
      console.error("Error during fetchSuggestions:", error);
      suggestionsBreakdown = {}; // Ensure clean state on error
    }
}
  function updateParticipantData(discountedCartItems) {
    // Create a map of item IDs to their new discounted prices for easy lookup
    const discountedPriceMap = new Map();
    discountedCartItems.forEach((item) => {
      if (item.discounted_unit_price) {
        discountedPriceMap.set(item.id, item.discounted_unit_price);
      }
    });

    // Now, update the allParticipants array
    allParticipants = allParticipants.map((participant) => {
      let newTotal = 0;
      const updatedItems = participant.items.map((item) => {
        const discountedPrice = discountedPriceMap.get(item.id);

        // Create a copied item to avoid unintended side-effects if needed,
        // though direct mutation is fine here since we are recalculating the total.
        const updatedItem = { ...item };

        if (discountedPrice !== undefined) {
          // If a discount was applied, update the item
          updatedItem.discounted_unit_price = discountedPrice;
          newTotal += discountedPrice * item.quantity;
        } else {
          // Otherwise, use the original price for the total calculation
          newTotal += parseFloat(item.unit_price) * item.quantity;
        }
        return updatedItem;
      });

      // Return the updated participant object with the new items and total
      return {
        ...participant,
        items: updatedItems,
        total: newTotal,
      };
    });

    console.log("Updated allParticipants with discounts:", allParticipants);
  }
  
    onMount(async () => {
    // --- Initial Setup (unchanged) ---
    const superuser = await searchUsers("kelly");
    userId.set(superuser.id);
    const cartResponse = await (await fetch(`${baseURL}/shared-carts/`)).json();
    cartId.set(cartResponse[0].id);

    // --- Data Fetching with Promise.all ---

    // Get the list of baskets first
    const basketData = await (await fetch(`${baseURL}/baskets/`)).json();
    basketId.set(basketData[0].id); // Set the first basket ID

    // 1. Create an array to hold all our data-fetching promises
    const initialFetchPromises = [];

    // Add the promise for fetching the user's own basket and the shared cart info
    initialFetchPromises.push(fetchUserBasket());
    initialFetchPromises.push(fetchSharedCart());

    // Add a promise for each participant's basket
    for (const basket of basketData) {
      initialFetchPromises.push(createParticipantView(basket.id));
    }

    // 2. Wait for ALL of the above fetches to complete
    try {
      await Promise.all(initialFetchPromises);
      console.log("✅ All initial data has been fetched successfully.");
    } catch (err) {
      console.error("Error during initial data fetch:", err);
      // Handle error state if necessary
      return;
    }

    // 3. NOW, all data is loaded. Manually trigger the discount logic.
    // The reactive `cartItems` variable is now guaranteed to be complete.
    cartItems = applyDiscountsToCartItems(cartItems);
    updateParticipantData(cartItems);
    await fetchSuggestions();
    // 4. Trigger Svelte's reactivity by re-assigning the source arrays.
    // This ensures the sidebar and other components update with the initial discounted values.
    userBasketItems = [...userBasketItems];
    allParticipants = [...allParticipants];

  });
  </script>
  
  <h1 class="text-3xl font-bold mb-6">Order Summary</h1>
  
  <section class="mb-8">
  <h2 class="text-2xl font-bold mb-4 text-gray-800">My Basket</h2>

  <div class="bg-gradient-to-br from-white to-gray-50 border border-gray-200 rounded-xl shadow-lg overflow-hidden">
    {#if basketInfo}
      <!-- Enhanced Basket Header -->
      <div class="bg-gradient-to-r from-indigo-500 to-purple-600 text-white p-6">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-3">
            <div class="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center">
              <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z"/>
              </svg>
            </div>
            <div>
              <h3 class="text-xl font-bold">{basketInfo.user}'s Basket</h3>
              <p class="text-indigo-100 text-sm">
                {userItemCount} {userItemCount === 1 ? "item" : "items"}
              </p>
            </div>
          </div>
          <div class="text-right">
            <div class="text-2xl font-bold">{formatPrice(userTotal)}</div>
            {#if userSavings > 0}
              <div class="bg-emerald-400 text-emerald-900 px-3 py-1 rounded-full text-sm font-semibold mt-1">
                💰 Save {formatPrice(userSavings)}
              </div>
            {/if}
          </div>
        </div>
      </div>
    {/if}

    <!-- Basket Items -->
    <div class="p-6">
      {#if userBasketItems.length === 0}
        <div class="text-center py-12">
          <div class="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg class="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z"/>
            </svg>
          </div>
          <p class="text-gray-500 text-lg">Your basket is empty</p>
          <p class="text-gray-400 text-sm mt-1">Add some items to get started</p>
        </div>
      {:else}
        <div class="space-y-4">
          {#each userBasketItems as item (item.id)}
            <div
              class="group relative bg-white rounded-xl border transition-all duration-200 hover:shadow-md {isShared(item)
                ? 'border-violet-200 bg-gradient-to-br from-violet-50 to-purple-50 shadow-sm'
                : hasDiscount(item)
                  ? 'border-emerald-200 bg-gradient-to-br from-emerald-50 to-teal-50 shadow-sm'
                  : 'border-gray-200 hover:border-gray-300'}"
            >
              <div class="p-4">
                <div class="flex items-start gap-4">
                  <!-- Enhanced Product Image -->
                  <div class="relative flex-shrink-0">
                    <img
                      src={item.product.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                      alt={item.product.base_name}
                      class="w-16 h-16 object-cover rounded-lg shadow-sm ring-2 ring-white"
                    />
                    <!-- Quantity Badge -->
                    <div class="absolute -top-2 -right-2 w-6 h-6 bg-indigo-500 text-white text-xs font-bold rounded-full flex items-center justify-center shadow-md">
                      {item.quantity}
                    </div>
                  </div>
                  
                  <!-- Product Details -->
                  <div class="flex-1 min-w-0">
                    <div class="flex items-start justify-between">
                      <div class="flex-1">
                        <h4 class="font-semibold text-gray-900 text-base leading-tight">
                          {item.product.base_name}
                        </h4>
                        <p class="text-sm text-gray-500 mt-1">
                          {formatUnit(item.product.unit_quantity, item.product.unit_label)}
                        </p>
                      </div>
                      
                      <!-- Status Badge -->
                      {#if isShared(item)}
                        <div class="bg-gradient-to-r from-violet-500 to-purple-600 text-white px-3 py-1.5 rounded-full text-xs font-bold shadow-sm flex items-center space-x-1">
                          <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"/>
                          </svg>
                          <span>GROUP BUY</span>
                        </div>
                      {:else if hasDiscount(item)}
                        <div class="bg-gradient-to-r from-emerald-500 to-teal-600 text-white px-3 py-1.5 rounded-full text-xs font-bold shadow-sm flex items-center space-x-1">
                          <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"/>
                          </svg>
                          <span>OFFER</span>
                        </div>
                      {/if}
                    </div>
                    
                    <!-- Price Section -->
                    <div class="mt-3 flex items-center justify-between">
                      <div class="text-sm text-gray-600">
                        × {item.quantity} items
                      </div>
                      <div class="text-right">
                        {#if getItemSavings(item) > 0}
                          <div class="flex items-center space-x-2">
                            <span class="text-sm text-gray-500 line-through">
                              {formatPrice(getOriginalItemTotalPrice(item))}
                            </span>
                            <span class="text-lg font-bold {isShared(item) ? 'text-violet-600' : 'text-emerald-600'}">
                              {formatPrice(getFinalItemPrice(item))}
                            </span>
                          </div>
                          <div class="text-xs text-emerald-600 font-medium mt-1">
                            Save {formatPrice(getItemSavings(item))}
                          </div>
                        {:else}
                          <span class="text-lg font-bold text-indigo-600">
                            {formatPrice(getFinalItemPrice(item))}
                          </span>
                        {/if}
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Expandable Details Section -->
                {#if isShared(item)}
                  <div class="mt-4 pt-4 border-t border-violet-200">
                    <button 
                      on:click={() => expandedBreakdowns[item.id] = !expandedBreakdowns[item.id]}
                      class="w-full flex items-center justify-between text-sm text-violet-700 hover:text-violet-800 font-medium transition-colors"
                    >
                      <span class="flex items-center space-x-2">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
                        </svg>
                        <span>{expandedBreakdowns[item.id] ? 'Hide' : 'View'} Group Buy Details</span>
                      </span>
                      <svg 
                        class="w-4 h-4 transition-transform duration-200 {expandedBreakdowns[item.id] ? 'rotate-180' : ''}"
                        fill="none" 
                        stroke="currentColor" 
                        viewBox="0 0 24 24"
                      >
                        <path 
                          stroke-linecap="round" 
                          stroke-linejoin="round" 
                          stroke-width="2"
                          d="M19 9l-7 7-7-7" 
                        />
                      </svg>
                    </button>
                  </div>

                  <!-- Expanded Group Buy Details -->
                  {#if expandedBreakdowns[item.id]}
                    <div class="mt-4 bg-white rounded-lg p-4 border border-violet-200 shadow-sm">
                      {#each suggestionsBreakdown[String(item.id)] as share}
                        <!-- Your existing Group Buy Details content here -->
                        <!-- ... -->
                        <div class="flex items-center gap-3 mb-3">
                            <!-- Original Product -->
                            <div class="flex flex-col items-center">
                              <img
                                src={item.product.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                                alt={item.product.base_name}
                                class="w-12 h-12 object-cover rounded-md border-2 border-gray-200"
                              />
                              <span class="text-xs text-gray-500 mt-1 text-center">Your Item</span>
                            </div>
                            
                            <!-- Arrow -->
                            <div class="flex items-center justify-center h-12">
                              <svg class="w-5 h-5 text-violet-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 8l4 4m0 0l-4 4m4-4H3"/>
                              </svg>
                            </div>
                            
                            <!-- Group Buy Product and Name -->
                            <div class="flex items-center gap-3 flex-1">
                              <div class="flex flex-col items-center">
                                <img
                                  src={share.bulk_buy_product?.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                                  alt={share.bulk_buy_product_name}
                                  class="w-12 h-12 object-cover rounded-md border-2 border-violet-300"
                                />
                                <span class="text-xs text-violet-600 mt-1 text-center font-medium">Group Buy</span>
                              </div>
                              
                              <!-- Product Name -->
                              <div class="flex-1">
                                <p class="text-sm font-medium text-violet-700">
                                  {share.bulk_buy_product_name}
                                </p>
                              </div>
                            </div>
                          </div>
                          
                          <!-- Cost Breakdown -->
                        <div class="flex items-center gap-0 text-sm w-fit">
                            <div class="flex flex-col items-center text-center">
                            <p class="font-semibold text-gray-900 leading-none">
                                £{(getMyContribution(item).new_cost / getMyContribution(item).share).toFixed(2)}
                            </p>
                            <p class="text-xs text-gray-500 leading-tight mt-1">Group Price</p>
                            </div>
                            <div class="text-gray-400 text-lg mx-1">×</div>
                            <div class="flex flex-col items-center text-center">
                            <p class="font-medium text-gray-900 leading-none">
                                {getMyContribution(item).share.toFixed(2)}
                            </p>
                            <p class="text-xs text-gray-500 leading-tight mt-1">Your Share</p>
                            </div>
                            <div class="text-gray-400 text-lg mx-1">=</div>
                            <div class="flex flex-col items-center text-center">
                            <p class="text-lg font-bold leading-none text-emerald-700">
                                £{getMyContribution(item).new_cost.toFixed(2)}
                            </p>
                            <p class="text-xs leading-tight text-emerald-800 mt-1">You Pay</p>
                            </div>
                        </div>
                        
                        <!-- Savings highlight -->
                        <div class="mt-2 text-left">
                            <span class="text-sm font-medium text-emerald-600">
                            You save £{(getMyContribution(item).original_cost - getMyContribution(item).new_cost).toFixed(2)}!
                            </span>
                        </div>
                          
                          <!-- Contributors -->
                          {#if share.contributors.length > 1}
                            <div class="mt-3 pt-2 border-t border-violet-100">
                              <p class="text-xs font-medium text-violet-700 mb-2">Sharing with:</p>
                              <div class="flex flex-wrap gap-2">
                                {#each share.contributors.filter(c => c.original_basket_item_id !== String(item.id)) as contributor}
                                  <span class="bg-violet-100 text-violet-700 px-2 py-1 rounded-full text-xs">
                                    {contributor.user}
                                  </span>
                                {/each}
                              </div>
                            </div>
                          {/if}
                      {/each}
                    </div>
                  {/if}

                {:else if hasDiscount(item)}
                  <div class="mt-4 pt-4 border-t border-emerald-200">
                    <button
                      on:click={() => expandedOffers[item.id] = !expandedOffers[item.id]}
                      class="w-full flex items-center justify-between text-sm text-emerald-700 hover:text-emerald-800 font-medium transition-colors"
                    >
                      <span class="flex items-center space-x-2">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"/>
                        </svg>
                        <span>{expandedOffers[item.id] ? 'Hide' : 'View'} Offer Details</span>
                      </span>
                      <svg
                        class="w-4 h-4 transition-transform duration-200 {expandedOffers[item.id] ? 'rotate-180' : ''}"
                        fill="none" 
                        stroke="currentColor" 
                        viewBox="0 0 24 24"
                      >
                        <path 
                          stroke-linecap="round" 
                          stroke-linejoin="round" 
                          stroke-width="2"
                          d="M19 9l-7 7-7-7" 
                        />
                      </svg>
                    </button>
                
                    {#if expandedOffers[item.id]}
                      <div class="mt-3 bg-emerald-50 rounded-lg p-3 border border-emerald-200">
                        <div class="flex items-center space-x-2">
                          <svg class="w-5 h-5 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                          </svg>
                          <span class="text-sm font-medium text-emerald-800">
                            {item.product.offer} offer applied
                          </span>
                        </div>
                      </div>
                    {/if}
                  </div>
                {/if}
              </div>
            </div>
          {/each}
        </div>
      {/if}
    </div>
  </div>
</section>
  
<section>
    <h2 class="text-xl font-semibold mb-2">Other Participants</h2>
    <div class="space-y-6">
      {#if processedParticipants.length === 0}
        <div class="text-center py-8 text-gray-500">No one else has added items yet.</div>
      {:else}
        {#each processedParticipants as participant (participant.id)}
          <!-- Each participant follows the exact same format as "My Basket" -->
          <div class="bg-gradient-to-br from-white to-gray-50 border border-gray-200 rounded-xl shadow-lg overflow-hidden">
            <!-- Enhanced Basket Header -->
            <div class="bg-gradient-to-r from-indigo-500 to-purple-600 text-white p-6">
              <div class="flex items-center justify-between">
                <div class="flex items-center space-x-3">
                  <div class="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center">
                    <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z"/>
                    </svg>
                  </div>
                  <div>
                    <h3 class="text-xl font-bold">{participant.name}'s Basket</h3>
                    <p class="text-indigo-100 text-sm">
                      {participant.items.reduce((sum, i) => sum + i.quantity, 0)} {participant.items.reduce((sum, i) => sum + i.quantity, 0) === 1 ? "item" : "items"}
                    </p>
                  </div>
                </div>
                <div class="text-right">
                  <div class="text-2xl font-bold">{formatPrice(participant.total)}</div>
                  {#if participant.totalSavings > 0}
                    <div class="bg-emerald-400 text-emerald-900 px-3 py-1 rounded-full text-sm font-semibold mt-1">
                      💰 Save {formatPrice(participant.totalSavings)}
                    </div>
                  {/if}
                </div>
              </div>
            </div>
  
            <!-- Basket Items -->
            <div class="p-6">
              {#if participant.items.length === 0}
                <div class="text-center py-12">
                  <div class="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                    <svg class="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z"/>
                    </svg>
                  </div>
                  <p class="text-gray-500 text-lg">{participant.name}'s basket is empty</p>
                  <p class="text-gray-400 text-sm mt-1">No items added yet</p>
                </div>
              {:else}
                <div class="space-y-4">
                  {#each participant.items as item (item.id)}
                    <div
                      class="group relative bg-white rounded-xl border transition-all duration-200 hover:shadow-md {isShared(item)
                        ? 'border-violet-200 bg-gradient-to-br from-violet-50 to-purple-50 shadow-sm'
                        : hasDiscount(item)
                          ? 'border-emerald-200 bg-gradient-to-br from-emerald-50 to-teal-50 shadow-sm'
                          : 'border-gray-200 hover:border-gray-300'}"
                    >
                      <div class="p-4">
                        <div class="flex items-start gap-4">
                          <!-- Enhanced Product Image -->
                          <div class="relative flex-shrink-0">
                            <img
                              src={item.product.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                              alt={item.product.base_name}
                              class="w-16 h-16 object-cover rounded-lg shadow-sm ring-2 ring-white"
                            />
                            <!-- Quantity Badge -->
                            <div class="absolute -top-2 -right-2 w-6 h-6 bg-indigo-500 text-white text-xs font-bold rounded-full flex items-center justify-center shadow-md">
                              {item.quantity}
                            </div>
                          </div>
                          
                          <!-- Product Details -->
                          <div class="flex-1 min-w-0">
                            <div class="flex items-start justify-between">
                              <div class="flex-1">
                                <h4 class="font-semibold text-gray-900 text-base leading-tight">
                                  {item.product.base_name}
                                </h4>
                                <p class="text-sm text-gray-500 mt-1">
                                  {formatUnit(item.product.unit_quantity, item.product.unit_label)}
                                </p>
                              </div>
                              
                              <!-- Status Badge -->
                              {#if isShared(item)}
                                <div class="bg-gradient-to-r from-violet-500 to-purple-600 text-white px-3 py-1.5 rounded-full text-xs font-bold shadow-sm flex items-center space-x-1">
                                  <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"/>
                                  </svg>
                                  <span>GROUP BUY</span>
                                </div>
                              {:else if hasDiscount(item)}
                                <div class="bg-gradient-to-r from-emerald-500 to-teal-600 text-white px-3 py-1.5 rounded-full text-xs font-bold shadow-sm flex items-center space-x-1">
                                  <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"/>
                                  </svg>
                                  <span>OFFER</span>
                                </div>
                              {/if}
                            </div>
                            
                            <!-- Price Section -->
                            <div class="mt-3 flex items-center justify-between">
                              <div class="text-sm text-gray-600">
                                × {item.quantity} items
                              </div>
                              <div class="text-right">
                                {#if item.savings > 0}
                                  <div class="flex items-center space-x-2">
                                    <span class="text-sm text-gray-500 line-through">
                                      {formatPrice(getOriginalItemTotalPrice(item))}
                                    </span>
                                    <span class="text-lg font-bold {isShared(item) ? 'text-violet-600' : 'text-emerald-600'}">
                                      {formatPrice(item.finalPrice)}
                                    </span>
                                  </div>
                                  <div class="text-xs text-emerald-600 font-medium mt-1">
                                    Save {formatPrice(item.savings)}
                                  </div>
                                {:else}
                                  <span class="text-lg font-bold text-indigo-600">
                                    {formatPrice(item.finalPrice)}
                                  </span>
                                {/if}
                              </div>
                            </div>
                          </div>
                        </div>
  
                        <!-- Expandable Details Section -->
                        {#if isShared(item)}
                          <div class="mt-4 pt-4 border-t border-violet-200">
                            <button 
                              on:click={() => expandedBreakdowns[item.id] = !expandedBreakdowns[item.id]}
                              class="w-full flex items-center justify-between text-sm text-violet-700 hover:text-violet-800 font-medium transition-colors"
                            >
                              <span class="flex items-center space-x-2">
                                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
                                </svg>
                                <span>{expandedBreakdowns[item.id] ? 'Hide' : 'View'} Group Buy Details</span>
                              </span>
                              <svg 
                                class="w-4 h-4 transition-transform duration-200 {expandedBreakdowns[item.id] ? 'rotate-180' : ''}"
                                fill="none" 
                                stroke="currentColor" 
                                viewBox="0 0 24 24"
                              >
                                <path 
                                  stroke-linecap="round" 
                                  stroke-linejoin="round" 
                                  stroke-width="2"
                                  d="M19 9l-7 7-7-7" 
                                />
                              </svg>
                            </button>
                          </div>
  
                          <!-- Expanded Group Buy Details -->
                          {#if expandedBreakdowns[item.id]}
                            <div class="mt-4 bg-white rounded-lg p-4 border border-violet-200 shadow-sm">
                              {#each suggestionsBreakdown[String(item.id)] as share}
                                <div class="flex items-center gap-3 mb-3">
                                  <!-- Original Product -->
                                  <div class="flex flex-col items-center">
                                    <img
                                      src={item.product.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                                      alt={item.product.base_name}
                                      class="w-12 h-12 object-cover rounded-md border-2 border-gray-200"
                                    />
                                    <span class="text-xs text-gray-500 mt-1 text-center">Original Item</span>
                                  </div>
                                  
                                  <!-- Arrow -->
                                  <div class="flex items-center justify-center h-12">
                                    <svg class="w-5 h-5 text-violet-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 8l4 4m0 0l-4 4m4-4H3"/>
                                    </svg>
                                  </div>
                                  
                                  <!-- Group Buy Product and Name -->
                                  <div class="flex items-center gap-3 flex-1">
                                    <div class="flex flex-col items-center">
                                      <img
                                        src={share.bulk_buy_product?.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                                        alt={share.bulk_buy_product_name}
                                        class="w-12 h-12 object-cover rounded-md border-2 border-violet-300"
                                      />
                                      <span class="text-xs text-violet-600 mt-1 text-center font-medium">Group Buy</span>
                                    </div>
                                    
                                    <!-- Product Name -->
                                    <div class="flex-1">
                                      <p class="text-sm font-medium text-violet-700">
                                        {share.bulk_buy_product_name}
                                      </p>
                                    </div>
                                  </div>
                                </div>
                                
                                <!-- Cost Breakdown -->
                                <div class="flex items-center gap-0 text-sm w-fit">
                                  <div class="flex flex-col items-center text-center">
                                    <p class="font-semibold text-gray-900 leading-none">
                                      £{(getMyContribution(item).new_cost / getMyContribution(item).share).toFixed(2)}
                                    </p>
                                    <p class="text-xs text-gray-500 leading-tight mt-1">Group Price</p>
                                  </div>
                                  <div class="text-gray-400 text-lg mx-1">×</div>
                                  <div class="flex flex-col items-center text-center">
                                    <p class="font-medium text-gray-900 leading-none">
                                      {getMyContribution(item).share.toFixed(2)}
                                    </p>
                                    <p class="text-xs text-gray-500 leading-tight mt-1">Their Share</p>
                                  </div>
                                  <div class="text-gray-400 text-lg mx-1">=</div>
                                  <div class="flex flex-col items-center text-center">
                                    <p class="text-lg font-bold leading-none text-emerald-700">
                                      £{getMyContribution(item).new_cost.toFixed(2)}
                                    </p>
                                    <p class="text-xs leading-tight text-emerald-800 mt-1">They Pay</p>
                                  </div>
                                </div>
                                
                                <!-- Savings highlight -->
                                <div class="mt-2 text-left">
                                  <span class="text-sm font-medium text-emerald-600">
                                    They save £{(getMyContribution(item).original_cost - getMyContribution(item).new_cost).toFixed(2)}!
                                  </span>
                                </div>
                                
                                <!-- Contributors -->
                                {#if share.contributors.length > 1}
                                  <div class="mt-3 pt-2 border-t border-violet-100">
                                    <p class="text-xs font-medium text-violet-700 mb-2">Sharing with:</p>
                                    <div class="flex flex-wrap gap-2">
                                      {#each share.contributors.filter(c => c.original_basket_item_id !== String(item.id)) as contributor}
                                        <span class="bg-violet-100 text-violet-700 px-2 py-1 rounded-full text-xs">
                                          {contributor.user}
                                        </span>
                                      {/each}
                                    </div>
                                  </div>
                                {/if}
                              {/each}
                            </div>
                          {/if}
  
                        {:else if hasDiscount(item)}
                          <div class="mt-4 pt-4 border-t border-emerald-200">
                            <button
                              on:click={() => expandedOffers[item.id] = !expandedOffers[item.id]}
                              class="w-full flex items-center justify-between text-sm text-emerald-700 hover:text-emerald-800 font-medium transition-colors"
                            >
                              <span class="flex items-center space-x-2">
                                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"/>
                                </svg>
                                <span>{expandedOffers[item.id] ? 'Hide' : 'View'} Offer Details</span>
                              </span>
                              <svg
                                class="w-4 h-4 transition-transform duration-200 {expandedOffers[item.id] ? 'rotate-180' : ''}"
                                fill="none" 
                                stroke="currentColor" 
                                viewBox="0 0 24 24"
                              >
                                <path 
                                  stroke-linecap="round" 
                                  stroke-linejoin="round" 
                                  stroke-width="2"
                                  d="M19 9l-7 7-7-7" 
                                />
                              </svg>
                            </button>
                        
                            {#if expandedOffers[item.id]}
                              <div class="mt-3 bg-emerald-50 rounded-lg p-3 border border-emerald-200">
                                <div class="flex items-center space-x-2">
                                  <svg class="w-5 h-5 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                                  </svg>
                                  <span class="text-sm font-medium text-emerald-800">
                                    {item.product.offer} offer applied
                                  </span>
                                </div>
                              </div>
                            {/if}
                          </div>
                        {/if}
                      </div>
                    </div>
                  {/each}
                </div>
              {/if}
            </div>
          </div>
        {/each}
      {/if}
    </div>
  </section>
  