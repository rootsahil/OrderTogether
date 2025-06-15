<script>
  import { onMount } from "svelte";
  import { slide } from "svelte/transition";
  import { sidebarIsVisible } from "$lib/stores.js";
  import { goto } from '$app/navigation';


  // --- Props ---
  export let basketInfo = {};
  export let sharedCartInfo = {};
  export let userBasketItems = [];
  export let otherParticipants = [];
  // NEW: Receive the processed suggestions.
  export let suggestionsBreakdown = {};

  let activeTab = "user"; // 'user' or 'group'
  let expandedBreakdowns = {}; // Tracks visibility of share details for each item
  let expandedOffers = {}; // Tracks visibility of offer details for each item

  // --- Helper Functions for Shared & Discounted Items ---

  function isShared(item) {
    return suggestionsBreakdown && suggestionsBreakdown[String(item.id)];
  }
  function hasDiscount(item) {
    // An item has a regular discount ONLY if it's NOT part of a share.
    if (isShared(item)) return false;
    return (
      item.discounted_unit_price && item.discounted_unit_price < item.unit_price
    );
  }
  function getSuggestion(item) {
    const arr = suggestionsBreakdown[String(item.id)];
    return arr && arr[0];
  }

  function getMyContribution(item) {
    const sug = getSuggestion(item);
    return sug && sug.contributors.find(c => c.original_basket_item_id === String(item.id));
  }

  function getBulkBuyProduct(item) {
    const suggestion = getSuggestion(item);
    if (!suggestion) return null;
    
    // You'll need to pass this data from your backend
    // Either include it in suggestionsBreakdown or fetch it separately
    return suggestion.bulk_buy_product; // This should include image_url, base_name, etc.
  }

  function getOriginalItemTotalPrice(item) {
    return item.unit_price * item.quantity;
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

  function getItemSavings(item) {
    const originalPrice = getOriginalItemTotalPrice(item);
    const finalPrice = getFinalItemPrice(item);
    return originalPrice - finalPrice;
  }

  // --- Computed values ---
  // Recalculate totals using the new pricing logic.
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

  // Process other participants to include final prices and savings in their data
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

  $: groupTotal = userTotal + processedParticipants.reduce((sum, p) => sum + p.total, 0);
  $: groupSavings = userSavings + processedParticipants.reduce((sum, p) => sum + p.totalSavings, 0);
  $: sharedItemCount = otherParticipants.reduce(
    (participantSum, participant) =>
      participantSum +
      participant.items.reduce((itemSum, item) => itemSum + item.quantity, 0),
    0,
  );

  // --- Formatting ---
  function formatPrice(price) {
    if (price === undefined || price === null) return "£0.00";
    return `£${parseFloat(price).toFixed(2)}`;
  }

  function formatDateTime(dateString) {
    if (!dateString) return "Not set";
    const date = new Date(dateString);
    return date.toLocaleDateString("en-GB", {
      weekday: "short",
      day: "numeric",
      month: "short",
      hour: "2-digit",
      minute: "2-digit",
    });
  }
</script>
<div class="flex flex-col h-full">
  <!-- Header -->
  <div class="bg-gradient-to-r from-indigo-500 to-purple-600 text-white p-4 rounded-md">
    <div class="flex items-center justify-between mb-2">
      <h2 class="text-xl font-bold">Order Summary</h2>
      <button
        on:click={() => sidebarIsVisible.set(false)}
        class="text-white hover:text-purple-200 transition-colors"
      >
        <svg
          class="w-6 h-6"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M6 18L18 6M6 6l12 12"
          />
        </svg>
      </button>
    </div>
    {#if sharedCartInfo}
      <div class="text-sm opacity-90">
        <div>Delivery: {formatDateTime(sharedCartInfo.delivery_at)}</div>
        <div>Order by: {formatDateTime(sharedCartInfo.order_at)}</div>
      </div>
    {/if}
  </div>

  <!-- Tabs -->
  <div class="flex border-b border-gray-200 bg-white">
    <button
      class="flex-1 py-3 px-4 text-sm font-medium border-b-2 transition-colors {activeTab === 'user'
        ? 'border-indigo-500 text-indigo-600 bg-indigo-50'
        : 'border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50'}"
      on:click={() => (activeTab = "user")}
    >
      <div class="flex items-center justify-center gap-2">
        My Basket
        {#if userItemCount > 0}
          <span class="bg-indigo-500 text-white text-xs rounded-full px-2 py-0.5">
            {userItemCount}
          </span>
        {/if}
      </div>
    </button>
    <button
      class="flex-1 py-3 px-4 text-sm font-medium border-b-2 transition-colors {activeTab === 'group'
        ? 'border-emerald-500 text-emerald-600 bg-emerald-50'
        : 'border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50'}"
      on:click={() => (activeTab = "group")}
    >
      <div class="flex items-center justify-center gap-2">
        Everyone's Baskets
        {#if sharedItemCount > 0}
          <span class="bg-emerald-500 text-white text-xs rounded-full px-2 py-0.5">
            {sharedItemCount}
          </span>
        {/if}
      </div>
    </button>
  </div>

  <!-- Content -->
  <div class="flex-1 overflow-y-auto bg-gradient-to-br from-slate-50 to-gray-100">
    <!-- My Basket Tab -->
    {#if activeTab === "user"}
      <div class="p-4">
        {#if basketInfo}
          <div class="mb-4 p-3 bg-white rounded-lg shadow-sm border border-indigo-100">
            <h3 class="font-semibold text-gray-900">{basketInfo.user}'s Basket</h3>
            <div class="text-sm text-gray-600 mt-1">
              {userItemCount} {userItemCount === 1 ? "item" : "items"} •
              <span class="font-bold text-indigo-700">{formatPrice(userTotal)}</span>
              {#if userSavings > 0}
                <span class="text-emerald-600 font-medium ml-2">
                  (You save {formatPrice(userSavings)})
                </span>
              {/if}
            </div>
          </div>
        {/if}

        {#if userBasketItems.length === 0}
          <div class="text-center py-8 text-gray-500">Your basket is empty.</div>
        {:else}
          <div class="space-y-3">
            {#each userBasketItems as item (item.id)}
              <div
                class="p-3 bg-white rounded-lg shadow-sm transition-all {isShared(item)
                  ? 'ring-2 ring-violet-300 bg-violet-50'
                  : hasDiscount(item)
                    ? 'ring-2 ring-emerald-200 bg-emerald-50'
                    : 'hover:shadow-md'}"
              >
                <div class="flex items-start gap-3">
                  <img
                    src={item.product.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                    alt={item.product.base_name}
                    class="w-12 h-12 object-cover rounded-md flex-shrink-0 ring-1 ring-gray-200"
                  />
                  <div class="flex-1 min-w-0">
                    <div class="flex items-start justify-between">
                      <div>
                        <h4 class="font-medium text-gray-900 text-sm">
                          {item.product.base_name}
                        </h4>
                        <p class="text-xs text-gray-500 mb-1">
                          {formatUnit(item.product.unit_quantity, item.product.unit_label)}
                        </p>
                      </div>
                      {#if isShared(item)}
                        <div class="bg-gradient-to-r from-violet-500 to-purple-600 text-white px-2 py-1 rounded-full text-xs font-bold ml-2 shadow-sm">
                          GROUP BUY
                        </div>
                      {:else if hasDiscount(item)}
                        <div class="bg-gradient-to-r from-emerald-500 to-teal-600 text-white px-2 py-1 rounded-full text-xs font-bold ml-2 shadow-sm">
                          OFFER
                        </div>
                      {/if}
                    </div>
                    <div class="flex items-center justify-between mt-2">
                      <span class="text-sm text-gray-600">×{item.quantity}</span>
                      <div class="text-right">
                        {#if getItemSavings(item) > 0}
                          <div class="text-xs text-gray-500 line-through">
                            {formatPrice(getOriginalItemTotalPrice(item))}
                          </div>
                          <div class="font-semibold text-sm {isShared(item) ? 'text-violet-600' : 'text-emerald-600'}">
                            {formatPrice(getFinalItemPrice(item))}
                          </div>
                        {:else}
                          <span class="font-semibold text-sm text-indigo-700">{formatPrice(getFinalItemPrice(item))}</span>
                        {/if}
                      </div>
                    </div>
                  </div>
                </div>

                <!-- SHARE BREAKDOWN (Fixed Structure) -->
                {#if isShared(item)}
                  <div class="mt-2 pt-2 border-t border-violet-100">
                    <button 
                      on:click={() => expandedBreakdowns[item.id] = !expandedBreakdowns[item.id]}
                      class="text-xs text-violet-600 hover:text-violet-700 hover:underline w-full text-left flex items-center justify-between"
                    >
                      <span>{expandedBreakdowns[item.id] ? 'Hide' : 'Show'} Group Buy Details</span>
                      <svg 
                        class="w-3 h-3 transition-transform {expandedBreakdowns[item.id] ? 'rotate-180' : ''}"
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
                    <div class="mt-3 -mx-3 bg-gradient-to-br from-violet-50 to-purple-50 rounded-lg p-3 border border-violet-200">
                      {#each suggestionsBreakdown[String(item.id)] as share}
                        <!-- Group Buy Product Display -->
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
                        <div class="bg-white rounded-lg p-3 shadow-sm border border-violet-100">
                          <div class="flex items-center justify-between text-sm">
                            <div class="flex flex-col items-center min-w-[70px] text-center">
                              <p class="font-semibold text-gray-900 leading-none">
                                £{(getMyContribution(item).new_cost / getMyContribution(item).share).toFixed(2)}
                              </p>
                              <p class="text-xs text-gray-500 leading-tight mt-1">Group Price</p>
                            </div>
                            
                            <div class="text-gray-400 text-lg px-2">×</div>
                            
                            <div class="flex flex-col items-center min-w-[60px] text-center">
                              <p class="font-medium text-gray-900 leading-none">
                                {getMyContribution(item).share.toFixed(2)}
                              </p>
                              <p class="text-xs text-gray-500 leading-tight mt-1">Your Share</p>
                            </div>
                            
                            <div class="text-gray-400 text-lg px-2">=</div>
                            
                            <div class="flex flex-col items-center min-w-[70px] text-center">
                              <p class="text-lg font-bold leading-none text-emerald-700">
                                £{getMyContribution(item).new_cost.toFixed(2)}
                              </p>
                              <p class="text-xs leading-tight text-emerald-800 mt-1">You Pay</p>
                            </div>
                          </div>
                          
                          <!-- Savings highlight -->
                          <div class="mt-2 pt-2 border-t border-gray-100 text-center">
                            <span class="text-sm font-medium text-emerald-600">
                              You save £{(getMyContribution(item).original_cost - getMyContribution(item).new_cost).toFixed(2)}!
                            </span>
                          </div>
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

                <!-- OFFER BREAKDOWN -->
                {:else if hasDiscount(item)}
                  <div class="mt-2 pt-2 border-t border-emerald-100">
                    <button
                      on:click={() => expandedOffers[item.id] = !expandedOffers[item.id]}
                      class="text-xs text-emerald-600 hover:text-emerald-700 hover:underline w-full text-left flex items-center justify-between"
                    >
                      <span>{expandedOffers[item.id] ? 'Hide' : 'Show'} Offer Details</span>
                      <svg
                        class="w-3 h-3 transition-transform {expandedOffers[item.id] ? 'rotate-180' : ''}"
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
                      <div transition:slide class="text-xs text-gray-700 mt-2 pl-2 border-l-2 border-emerald-200">
                        <p class="font-medium">› {item.product.offer} offer applied</p>
                      </div>
                    {/if}
                  </div>
                {/if}
              </div>
            {/each}
          </div>
        {/if}
      </div>
    {/if}
      
    <!-- Everyone's Baskets Tab -->
    {#if activeTab === "group"}
      <div class="p-4">
        {#if processedParticipants.length === 0}
          <div class="text-center py-8 text-gray-500">No one else has added items yet.</div>
        {:else}
          <div class="space-y-6">
            {#each processedParticipants as participant (participant.id)}
              <div>
                <div class="mb-3 p-3 bg-white rounded-lg shadow-sm border border-emerald-100">
                  <h3 class="font-semibold text-gray-900">{participant.name}'s Basket</h3>
                  <div class="text-sm text-gray-600 mt-1">
                    {participant.items.reduce((sum, i) => sum + i.quantity, 0)} items •
                    <span class="font-bold text-indigo-700">{formatPrice(participant.total)}</span>
                    {#if participant.totalSavings > 0}
                      <span class="text-emerald-600 font-medium ml-2">
                        (Saves {formatPrice(participant.totalSavings)})
                      </span>
                    {/if}
                  </div>
                </div>
                <div class="space-y-3">
                  {#each participant.items as item (item.id)}
                    <div class="p-3 bg-white rounded-lg shadow-sm transition-all {isShared(item) ? 'ring-2 ring-violet-300 bg-violet-50' : hasDiscount(item) ? 'ring-2 ring-emerald-200 bg-emerald-50' : 'hover:shadow-md'}">
                      <div class="flex items-start gap-3">
                        <img 
                          src={item.product.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"} 
                          alt={item.product.base_name} 
                          class="w-12 h-12 object-cover rounded-md flex-shrink-0 ring-1 ring-gray-200" 
                        />
                        <div class="flex-1 min-w-0">
                          <div class="flex items-start justify-between">
                            <div>
                              <h4 class="font-medium text-gray-900 text-sm">{item.product.base_name}</h4>
                              <p class="text-xs text-gray-500 mb-1">
                                {formatUnit(item.product.unit_quantity, item.product.unit_label)}
                              </p>
                            </div>
                            {#if isShared(item)}
                              <div class="bg-gradient-to-r from-violet-500 to-purple-600 text-white px-2 py-1 rounded-full text-xs font-bold ml-2 shadow-sm">SHARED</div>
                            {:else if hasDiscount(item)}
                              <div class="bg-gradient-to-r from-emerald-500 to-teal-600 text-white px-2 py-1 rounded-full text-xs font-bold ml-2 shadow-sm">OFFER</div>
                            {/if}
                          </div>
                          <div class="flex items-center justify-between mt-2">
                            <span class="text-sm text-gray-600">×{item.quantity}</span>
                            <div class="text-right">
                              {#if item.savings > 0}
                                <div class="text-xs text-gray-500 line-through">{formatPrice(getOriginalItemTotalPrice(item))}</div>
                                <div class="font-semibold text-sm {isShared(item) ? 'text-violet-600' : 'text-emerald-600'}">{formatPrice(item.finalPrice)}</div>
                              {:else}
                                <span class="font-semibold text-sm text-indigo-700">{formatPrice(item.finalPrice)}</span>
                              {/if}
                            </div>
                          </div>

                          <!-- SHARE BREAKDOWN -->
                        </div>
                      </div>
                      {#if isShared(item)}
                        <div class="mt-2 pt-2 border-t border-violet-100">
                          <button 
                            on:click={() => expandedBreakdowns[item.id] = !expandedBreakdowns[item.id]}
                            class="text-xs text-violet-600 hover:text-violet-700 hover:underline w-full text-left flex items-center justify-between"
                          >
                            <span>{expandedBreakdowns[item.id] ? 'Hide' : 'Show'} Group Buy Details</span>
                            <svg 
                              class="w-3 h-3 transition-transform {expandedBreakdowns[item.id] ? 'rotate-180' : ''}"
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
                          <div class="mt-3 -mx-3 bg-gradient-to-br from-violet-50 to-purple-50 rounded-lg p-3 border border-violet-200">
                            {#each suggestionsBreakdown[String(item.id)] as share}
                              <!-- Group Buy Product Display -->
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
                              <div class="bg-white rounded-lg p-3 shadow-sm border border-violet-100">
                                <div class="flex items-center justify-between text-sm">
                                  <div class="flex flex-col items-center min-w-[70px] text-center">
                                    <p class="font-semibold text-gray-900 leading-none">
                                      £{(getMyContribution(item).new_cost / getMyContribution(item).share).toFixed(2)}
                                    </p>
                                    <p class="text-xs text-gray-500 leading-tight mt-1">Group Price</p>
                                  </div>
                                  
                                  <div class="text-gray-400 text-lg px-2">×</div>
                                  
                                  <div class="flex flex-col items-center min-w-[60px] text-center">
                                    <p class="font-medium text-gray-900 leading-none">
                                      {getMyContribution(item).share.toFixed(2)}
                                    </p>
                                    <p class="text-xs text-gray-500 leading-tight mt-1">Your Share</p>
                                  </div>
                                  
                                  <div class="text-gray-400 text-lg px-2">=</div>
                                  
                                  <div class="flex flex-col items-center min-w-[70px] text-center">
                                    <p class="text-lg font-bold leading-none text-emerald-700">
                                      £{getMyContribution(item).new_cost.toFixed(2)}
                                    </p>
                                    <p class="text-xs leading-tight text-emerald-800 mt-1">You Pay</p>
                                  </div>
                                </div>
                                
                                <!-- Savings highlight -->
                                <div class="mt-2 pt-2 border-t border-gray-100 text-center">
                                  <span class="text-sm font-medium text-emerald-600">
                                    You save £{(getMyContribution(item).original_cost - getMyContribution(item).new_cost).toFixed(2)}!
                                  </span>
                                </div>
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

                      <!-- OFFER BREAKDOWN -->
                      {:else if hasDiscount(item)}
                        <div class="mt-2 pt-2 border-t border-emerald-100">
                          <button
                            on:click={() => expandedOffers[item.id] = !expandedOffers[item.id]}
                            class="text-xs text-emerald-600 hover:text-emerald-700 hover:underline w-full text-left flex items-center justify-between"
                          >
                            <span>{expandedOffers[item.id] ? 'Hide' : 'Show'} Offer Details</span>
                            <svg
                              class="w-3 h-3 transition-transform {expandedOffers[item.id] ? 'rotate-180' : ''}"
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
                            <div transition:slide class="text-xs text-gray-700 mt-2 pl-2 border-l-2 border-emerald-200">
                              <p class="font-medium">› {item.product.offer} offer applied</p>
                            </div>
                          {/if}
                        </div>
                      {/if}
                    </div>
                  {/each}
                </div>
              </div>
            {/each}
          </div>
        {/if}
      </div>
    {/if}
  </div>

  <!-- Footer / Checkout -->
  <div class="border-t border-gray-200 p-4 bg-gradient-to-r from-slate-100 to-gray-100">
    {#if activeTab === "user"}
      <div class="text-center">
        <div class="text-lg font-bold text-gray-900 mb-1">
          Personal Total: <span class="text-indigo-700">{formatPrice(userTotal)}</span>
        </div>
        {#if userSavings > 0}
          <div class="text-sm text-emerald-600 font-medium mb-2">You saved {formatPrice(userSavings)}!</div>
        {/if}
        <button class="w-full bg-gradient-to-r from-indigo-500 to-purple-600 text-white py-3 px-4 rounded-lg hover:from-indigo-600 hover:to-purple-700 transition-all duration-200 font-semibold shadow-md hover:shadow-lg"
         on:click={() => goto('/order-summary')}>
          Update Basket
        </button>
      </div>
    {:else if activeTab === "group"}
      <div class="text-center">
        <div class="text-lg font-bold text-gray-900 mb-1">
          Group Total: <span class="text-indigo-700">{formatPrice(groupTotal)}</span>
        </div>
        {#if groupSavings > 0}
          <div class="text-sm text-emerald-600 font-medium mb-2">Total group savings: {formatPrice(groupSavings)}!</div>
        {/if}
      </div>
    {/if}
  </div>
</div>