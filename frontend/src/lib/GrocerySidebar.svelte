<script>
  import { onMount } from "svelte";
  import { baseURL } from "$lib/constants";
  import { cartId, basketId, cart, sidebarIsVisible } from "$lib/stores.js";
  import { writable } from "svelte/store";
  import Page from "../routes/+page.svelte";

  // Props
  export let basketInfo = {};
  export let sharedCartInfo = {};
  export let userBasketItems = [];
  export let otherUserItems = []; // Kept for calculating overall group total
  export let otherParticipants = [];
  export let suggestions = [];

  let loading = false;
  let error = null;
  let activeTab = "user"; // 'user' or 'group'

  // Helper function to get shared pricing info for a basket item
  function getSharedPricingInfo(basketItemId) {
      if (!suggestions || !Array.isArray(suggestions) || suggestions.length === 0) {
      return [];
    }
    
    for (const suggestion of suggestions) {
      const bulkItem = suggestion.suggested_bulk_items.find(
        item => item.original_basket_item_id === basketItemId
      );
      if (bulkItem) {
        if (bulkItem.contributions.length == 1 && bulkItem.original_product_name === bulkItem.contributions[0].bulk_product_name){
          return { hasSharedPricing: false };

        }
        // Calculate total shared cost and original cost
        const totalSharedCost = bulkItem.contributions.reduce(
          (sum, contrib) => sum + parseFloat(contrib.new_cost), 0
        );
        const totalOriginalCost = bulkItem.contributions.reduce(
          (sum, contrib) => sum + parseFloat(contrib.original_cost), 0
        );
        
        return {
          hasSharedPricing: true,
          sharedUnitPrice: totalSharedCost / bulkItem.quantity,
          originalUnitPrice: totalOriginalCost / bulkItem.quantity,
          contributions: bulkItem.contributions,
          totalSavings: totalOriginalCost - totalSharedCost
        };
      }
    }
    return { hasSharedPricing: false };
  }

  // Helper function to get bulk product explanations for a basket item
  function getBulkExplanation(basketItemId) {
    if (!suggestions || !Array.isArray(suggestions) || suggestions.length === 0) {
    return [];
  }
  
    for (const suggestion of suggestions) {
      const bulkItem = suggestion.suggested_bulk_items.find(
        item => item.original_basket_item_id === basketItemId
      );
      if (bulkItem) {
        return bulkItem.contributions.map(contrib => ({
          bulkProductName: contrib.bulk_product_name,
          share: contrib.share,
          unitsContributed: contrib.units_contributed
        }));
      }
    }
    return [];
  }

  // Computed values - now using shared pricing when available, then discounted, then regular
  $: userTotal = userBasketItems.reduce((sum, item) => {
    const sharedInfo = getSharedPricingInfo(item.id);
    let price;
    if (sharedInfo.hasSharedPricing) {
      price = sharedInfo.sharedUnitPrice;
    } else {
      price = item.discounted_unit_price || item.unit_price;
    }
    return sum + price * item.quantity;
  }, 0);

  // This now calculates the grand total of ALL other participants.
  $: sharedTotal = otherParticipants.reduce(
    (sum, participant) => sum + participant.total,
    0,
  );

  $: userItemCount = userBasketItems.reduce(
    (sum, item) => sum + item.quantity,
    0,
  );

  // This calculates the total item count for all other participants.
  $: sharedItemCount = otherParticipants.reduce(
    (participantSum, participant) => {
      return (
        participantSum +
        participant.items.reduce((itemSum, item) => itemSum + item.quantity, 0)
      );
    },
    0,
  );

  // Calculate savings including shared pricing
  $: userSavings = userBasketItems.reduce((sum, item) => {
    const sharedInfo = getSharedPricingInfo(item.id);
    if (sharedInfo.hasSharedPricing) {
      return sum + sharedInfo.totalSavings;
    } else if (
      item.discounted_unit_price &&
      item.discounted_unit_price < item.unit_price
    ) {
      return (
        sum + (item.unit_price - item.discounted_unit_price) * item.quantity
      );
    }
    return sum;
  }, 0);

  // Calculate total savings across all other participants including shared pricing
  $: sharedSavings = otherParticipants.reduce((participantSum, participant) => {
    return (
      participantSum +
      participant.items.reduce((itemSum, item) => {
        const sharedInfo = getSharedPricingInfo(item.id);
        if (sharedInfo.hasSharedPricing) {
          return itemSum + sharedInfo.totalSavings;
        } else if (
          item.discounted_unit_price &&
          item.discounted_unit_price < item.unit_price
        ) {
          return (
            itemSum +
            (item.unit_price - item.discounted_unit_price) * item.quantity
          );
        }
        return itemSum;
      }, 0)
    );
  }, 0);

  onMount(() => {
    console.log("Cart id and basket id:", $basketId, $cartId);
    console.log("Sidebar received otherParticipants:", otherParticipants);
    console.log("Sidebar received suggestions:", suggestions);
  });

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

  function hasDiscount(item) {
    return (
      item.discounted_unit_price && item.discounted_unit_price < item.unit_price
    );
  }

  function hasShared(item) {
    const sharedInfo = getSharedPricingInfo(item.id);
    return sharedInfo.hasSharedPricing;
  }

  function getItemTotalPrice(item) {
    const sharedInfo = getSharedPricingInfo(item.id);
    let price;
    if (sharedInfo.hasSharedPricing) {
      price = sharedInfo.sharedUnitPrice;
    } else {
      price = item.discounted_unit_price || item.unit_price;
    }
    return price * item.quantity;
  }

  function getOriginalItemTotalPrice(item) {
    return item.unit_price * item.quantity;
  }

  function formatShare(share) {
    if (share === 1) return "Full item";
    const percentage = (share * 100).toFixed(1);
    return `${percentage}%`;
  }
</script>

<div
  class="right-0 top-0 h-full bg-white shadow-2xl border-l border-gray-200 transform transition-transform duration-300 z-50 {$sidebarIsVisible
    ? 'translate-x-0'
    : 'translate-x-full'}"
>
  <div class="flex flex-col h-full">
    <div class="bg-gradient-to-r from-blue-600 to-blue-700 text-white p-4">
      <div class="flex items-center justify-between mb-2">
        <h2 class="text-xl font-bold">Order Summary</h2>
        <button
          on:click={() => sidebarIsVisible.set(false)}
          class="text-white hover:text-gray-200"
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

    <div class="flex border-b border-gray-200">
      <button
        class="flex-1 py-3 px-4 text-sm font-medium border-b-2 transition-colors {activeTab ===
        'user'
          ? 'border-blue-600 text-blue-600 bg-blue-50'
          : 'border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50'}"
        on:click={() => (activeTab = "user")}
      >
        <div class="flex items-center justify-center gap-2">
          <svg
            class="w-4 h-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            ><path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"
            /></svg
          >
          My Basket
          {#if userItemCount > 0}
            <span
              class="bg-blue-600 text-white text-xs rounded-full px-2 py-0.5 min-w-[1.25rem] h-5 flex items-center justify-center"
            >
              {userItemCount}
            </span>
          {/if}
        </div>
      </button>

      <button
        class="flex-1 py-3 px-4 text-sm font-medium border-b-2 transition-colors {activeTab ===
        'group'
          ? 'border-blue-600 text-blue-600 bg-blue-50'
          : 'border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50'}"
        on:click={() => (activeTab = "group")}
      >
        <div class="flex items-center justify-center gap-2">
          <svg
            class="w-4 h-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            ><path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
            /></svg
          >
          Everyone's Baskets
          {#if sharedItemCount > 0}
            <span
              class="bg-green-600 text-white text-xs rounded-full px-2 py-0.5 min-w-[1.25rem] h-5 flex items-center justify-center"
            >
              {sharedItemCount}
            </span>
          {/if}
        </div>
      </button>
    </div>

    <div class="flex-1 overflow-y-auto bg-gray-50">
      {#if loading}
        <div class="flex items-center justify-center h-32">
          <div
            class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"
          ></div>
        </div>
      {:else if error}
        <div class="p-4 text-center">
          <div class="text-red-600 text-sm mb-2">Error loading data</div>
        </div>
      {:else}
        {#if activeTab === "user"}
          <div class="p-4">
            {#if basketInfo}
              <div class="mb-4 p-3 bg-white rounded-lg shadow-sm">
                <h3 class="font-semibold text-gray-900">
                  {basketInfo.user}'s Basket
                </h3>
                <div class="text-sm text-gray-600 mt-1">
                  {userItemCount}
                  {userItemCount === 1 ? "item" : "items"} •
                  <span class="font-bold">{formatPrice(userTotal)}</span>
                  {#if userSavings > 0}
                    <span class="text-green-600 font-medium ml-2">
                      (You save {formatPrice(userSavings)})
                    </span>
                  {/if}
                </div>
              </div>
            {/if}

            {#if userBasketItems.length === 0}
              <div class="text-center py-8 text-gray-500">
                <svg
                  class="w-12 h-12 mx-auto mb-3 text-gray-300"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                  ><path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="1"
                    d="M3 3h2l.401 2M7 13h10l4-8H5.401m2.593 0L5 3M7 13L5.401 3M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v4a2 2 0 01-2 2H9a2 2 0 01-2-2v-4m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2 2v4.01"
                  /></svg
                >
                <p>Your basket is empty</p>
                <p class="text-xs mt-1">Add items to get started</p>
              </div>
            {:else}
              <div class="space-y-3">
                {#each userBasketItems as item}
                  {@const sharedInfo = getSharedPricingInfo(item.id)}
                  {@const bulkExplanations = getBulkExplanation(item.id)}
                  <div
                    class="flex items-start gap-3 p-3 bg-white rounded-lg shadow-sm {hasDiscount(
                      item,
                    )
                      ? 'ring-2 ring-green-200'
                      : hasShared(item)
                      ? 'ring-2 ring-purple-200'
                      : ''}"
                  >
                    <img
                      src={item.product.image_url ||
                        "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                      alt={item.product.base_name}
                      class="w-12 h-12 object-cover rounded-md flex-shrink-0"
                    />
                    <div class="flex-1 min-w-0">
                      <div class="flex items-start justify-between">
                        <div>
                          <h4 class="font-medium text-gray-900 text-sm">
                            {item.product.base_name}
                          </h4>
                          <p class="text-xs text-gray-500 mb-1">
                            {item.product.unit_quantity}{item.product
                              .unit_label === "kg"
                              ? "g"
                              : item.product.unit_label}
                          </p>
                        </div>
                        <div class="flex gap-1">
                          {#if hasDiscount(item)}
                            <div
                              class="bg-green-500 text-white px-2 py-1 rounded-full text-xs font-bold"
                            >
                              OFFER
                            </div>
                          {/if}
                          {#if hasShared(item)}
                            <div
                              class="bg-purple-500 text-white px-2 py-1 rounded-full text-xs font-bold"
                            >
                              SHARED
                            </div>
                          {/if}
                        </div>
                      </div>
                      <div class="flex items-center justify-between mt-2">
                        <span class="text-sm text-gray-600"
                          >×{item.quantity}</span
                        >
                        <div class="text-right">
                          {#if hasShared(item)}
                            <div class="text-xs text-gray-500 line-through">
                              {formatPrice(getOriginalItemTotalPrice(item))}
                            </div>
                            <div class="font-semibold text-sm text-purple-600">
                              {formatPrice(getItemTotalPrice(item))}
                            </div>
                          {:else if hasDiscount(item)}
                            <div class="text-xs text-gray-500 line-through">
                              {formatPrice(getOriginalItemTotalPrice(item))}
                            </div>
                            <div class="font-semibold text-sm text-green-600">
                              {formatPrice(getItemTotalPrice(item))}
                            </div>
                          {:else}
                            <span class="font-semibold text-sm"
                              >{formatPrice(getItemTotalPrice(item))}</span
                            >
                          {/if}
                        </div>
                      </div>
                      
                      {#if hasShared(item) && bulkExplanations.length > 0}
                        <div class="mt-2 p-2 bg-purple-50 rounded-md">
                          <div class="text-xs font-medium text-purple-800 mb-1">
                            Bulk Buying Details:
                          </div>
                          {#each bulkExplanations as explanation}
                            <div class="text-xs text-purple-700">
                              • {formatShare(explanation.share)} of {explanation.bulkProductName}
                              {#if explanation.unitsContributed !== 1}
                                ({explanation.unitsContributed} units contributed)
                              {/if}
                            </div>
                          {/each}
                        </div>
                      {/if}
                    </div>
                  </div>
                {/each}
              </div>
            {/if}
          </div>
        {/if}

        {#if activeTab === "group"}
          <div class="p-4">
            {#if otherParticipants.length === 0}
              <div class="text-center py-8 text-gray-500">
                <svg
                  class="w-12 h-12 mx-auto mb-3 text-gray-300"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                  ><path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="1"
                    d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
                  /></svg
                >
                <p>No one else has added items yet.</p>
              </div>
            {:else}
              <div class="space-y-6">
                {#each otherParticipants as participant (participant.id)}
                  <div>
                    <div class="mb-3 p-3 bg-white rounded-lg shadow-sm">
                      <h3 class="font-semibold text-gray-900">
                        {participant.name}'s Basket
                      </h3>
                      <div class="text-sm text-gray-600 mt-1">
                        {participant.items.reduce(
                          (sum, i) => sum + i.quantity,
                          0,
                        )} items •
                        <span class="font-bold"
                          >{formatPrice(participant.total)}</span
                        >
                      </div>
                    </div>

                    <div class="space-y-3">
                      {#each participant.items as item (item.id)}
                        {@const sharedInfo = getSharedPricingInfo(item.id)}
                        {@const bulkExplanations = getBulkExplanation(item.id)}
                        <div
                          class="flex items-start gap-3 p-3 bg-white rounded-lg shadow-sm {hasDiscount(
                            item,
                          )
                            ? 'ring-2 ring-green-200'
                            : hasShared(item)
                            ? 'ring-2 ring-purple-200'
                            : ''}"
                        >
                          <img
                            src={item.product.image_url ||
                              "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                            alt={item.product.base_name}
                            class="w-12 h-12 object-cover rounded-md flex-shrink-0"
                          />
                          <div class="flex-1 min-w-0">
                            <div class="flex items-start justify-between">
                              <div>
                                <h4 class="font-medium text-gray-900 text-sm">
                                  {item.product.base_name}
                                </h4>
                                <p class="text-xs text-gray-500 mb-1">
                                  {item.product.unit_quantity}{item.product
                                    .unit_label === "kg"
                                    ? "g"
                                    : item.product.unit_label}
                                </p>
                              </div>
                              <div class="flex gap-1">
                                {#if hasDiscount(item)}
                                  <div
                                    class="bg-green-500 text-white px-2 py-1 rounded-full text-xs font-bold"
                                  >
                                    OFFER
                                  </div>
                                {/if}
                                {#if hasShared(item)}
                                  <div
                                    class="bg-purple-500 text-white px-2 py-1 rounded-full text-xs font-bold"
                                  >
                                    SHARED
                                  </div>
                                {/if}
                              </div>
                            </div>
                            <div class="flex items-center justify-between mt-2">
                              <span class="text-sm text-gray-600"
                                >×{item.quantity}</span
                              >
                              <div class="text-right">
                                {#if hasShared(item)}
                                  <div class="text-xs text-gray-500 line-through">
                                    {formatPrice(getOriginalItemTotalPrice(item))}
                                  </div>
                                  <div class="font-semibold text-sm text-purple-600">
                                    {formatPrice(getItemTotalPrice(item))}
                                  </div>
                                {:else if hasDiscount(item)}
                                  <div
                                    class="text-xs text-gray-500 line-through"
                                  >
                                    {formatPrice(
                                      getOriginalItemTotalPrice(item),
                                    )}
                                  </div>
                                  <div
                                    class="font-semibold text-sm text-green-600"
                                  >
                                    {formatPrice(getItemTotalPrice(item))}
                                  </div>
                                {:else}
                                  <span class="font-semibold text-sm"
                                    >{formatPrice(
                                      getItemTotalPrice(item),
                                    )}</span
                                  >
                                {/if}
                              </div>
                            </div>
                            
                            {#if hasShared(item) && bulkExplanations.length > 0}
                              <div class="mt-2 p-2 bg-purple-50 rounded-md">
                                <div class="text-xs font-medium text-purple-800 mb-1">
                                  Bulk Buying Details:
                                </div>
                                {#each bulkExplanations as explanation}
                                  <div class="text-xs text-purple-700">
                                    • {formatShare(explanation.share)} of {explanation.bulkProductName}
                                    {#if explanation.unitsContributed !== 1}
                                      ({explanation.unitsContributed} units contributed)
                                    {/if}
                                  </div>
                                {/each}
                              </div>
                            {/if}
                          </div>
                        </div>
                      {/each}
                    </div>
                  </div>
                {/each}
              </div>
            {/if}
          </div>
        {/if}
      {/if}
    </div>

    {#if !loading && !error}
      <div class="border-t border-gray-200 p-4 bg-gray-100">
        {#if activeTab === "user" && userTotal > 0}
          <div class="text-center">
            <div class="text-lg font-bold text-gray-900 mb-1">
              Personal Total: {formatPrice(userTotal)}
            </div>
            {#if userSavings > 0}<div
                class="text-sm text-green-600 font-medium mb-2"
              >
                You saved {formatPrice(userSavings)}!
              </div>{/if}
            <button
              class="w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition-colors font-semibold"
              >Update Basket</button
            >
          </div>
        {:else if activeTab === "group"}
          <div class="text-center">
            <div class="text-lg font-bold text-gray-900 mb-1">
              Group Total: {formatPrice(sharedTotal)}
            </div>
            {#if sharedSavings > 0}<div
                class="text-sm text-green-600 font-medium mb-2"
              >
                Total group savings: {formatPrice(sharedSavings)}!
              </div>{/if}
            {#if sharedCartInfo && sharedCartInfo.free_delivery_threshold}
              <div class="my-3">
                {#if userTotal + sharedTotal >= sharedCartInfo.free_delivery_threshold}
                  <div
                    class="flex items-center justify-center gap-1 text-green-600 text-sm font-semibold"
                  >
                    <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20"
                      ><path
                        fill-rule="evenodd"
                        d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                        clip-rule="evenodd"
                      ></path></svg
                    >
                    Free delivery unlocked!
                  </div>
                {:else}
                  <div class="text-sm text-gray-600">
                    Add <span class="font-bold"
                      >{formatPrice(
                        sharedCartInfo.free_delivery_threshold -
                          (userTotal + sharedTotal),
                      )}</span
                    > for free delivery
                  </div>
                  <div class="w-full bg-gray-200 rounded-full h-2 mt-1">
                    <div
                      class="bg-green-500 h-2 rounded-full transition-all duration-300"
                      style="width: {Math.min(
                        ((userTotal + sharedTotal) /
                          sharedCartInfo.free_delivery_threshold) *
                          100,
                        100,
                      )}%"
                    ></div>
                  </div>
                {/if}
              </div>
            {/if}
            <button
              class="w-full bg-green-600 text-white py-3 px-4 rounded-lg hover:bg-green-700 transition-colors font-semibold"
              >Proceed to Checkout</button
            >
          </div>
        {/if}
      </div>
    {/if}
  </div>
</div>