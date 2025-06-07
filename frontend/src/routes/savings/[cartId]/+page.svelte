<script>
  import { page } from "$app/state";
  import { goto } from "$app/navigation";
  import { onMount } from "svelte";
  import { shoppingListId, acceptedSavings } from "$lib/stores.js";
  import { baseURL } from "$lib/constants";

  $: acceptedSavings.set(
    suggestions.filter((s) => selected.includes(s.base_name)),
  );
  $: cartId = page?.params?.cartId;
  $: totalSavings = $acceptedSavings.reduce(
    (sum, s) => sum + s.user_savings,
    0,
  );

  function getCartIdFromUrl() {
    if (typeof window !== "undefined") {
      const path = window.location.pathname;
      const matches = path.match(/\/savings\/(\d+)/);
      return matches ? matches[1] : null;
    }
    return null;
  }

  // Debug logging
  $: console.log('Page object:', page);
  $: console.log('Page params:', page?.params);
  $: console.log('Cart ID:', cartId);
  $: console.log('Shopping List ID:', $shoppingListId);
  
  let suggestions = [];
  let loading = true;
  let error = false;
  let selected = [];
  onMount(() => {
    loadSavings();
  });

  function goBack() {
    // go back to the list of carts overview
    goto(`/carts`);
  }

  function generateProductImage(productName) {
    const colors = [
      "bg-red-200",
      "bg-blue-200",
      "bg-green-200",
      "bg-yellow-200",
      "bg-purple-200",
      "bg-pink-200",
    ];
    const colorIndex = productName.length % colors.length;
    return colors[colorIndex];
  }

  function isSelected(baseName) {
    return selected.includes(baseName);
  }

  async function loadSavings() {
    if (!cartId) {
      console.error("No cart ID found in URL");
      loading = false;
      error = true;
      return;
    }

    try {
      const params = new URLSearchParams({
        shopping_list_id: $shoppingListId ?? "",
      });
      const response = await fetch(`${baseURL}/shared-carts/${cartId}/suggestions?${params.toString()}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json'
        }
    });
      
      if (!response.ok) {
        throw new Error("Failed to fetch savings");
      }

      suggestions = await response.json();
      selected = suggestions.map((s) => s.base_name); // Initialize selected with base names
      console.log("Savings suggestions:", suggestions);
      loading = false;
    } catch (err) {
      console.error("Error fetching savings:", err);
      loading = false;
      error = true;
    }
  }

  async function confirmGroupBuy(){
      goto(`/sharing-cart/${cartId}`)
  }
  function calculateMyProportion({ user_units, total_units }) {
    const num = +user_units; // coerce string → number
    const den = +total_units;

    // greatest-common-divisor in one line
    const gcd = (a, b) => (b ? gcd(b, a % b) : a);

    const g = gcd(num, den); // reduce
    return `${num / g}/${den / g}`; // string like "1/2"
  }

  function calculateMyShare(suggestion) {
    return suggestion.user_share_of_bulk_cost;
  }

  function calculateTotalIndividualCost(suggestion) {
    return suggestion.user_normal_cost;
  }
</script>

<div class="bg-gray-50 min-h-screen">
  <!-- Header -->
  <div class="bg-white shadow-sm sticky top-0 z-10">
    <div class="px-4 py-4">
      <div class="flex items-center justify-between">
        <button class="p-2 -ml-2" on:click={goBack}>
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
              d="M15 19l-7-7 7-7"
            />
          </svg>
        </button>
        <h1 class="text-lg font-semibold text-gray-900">Group Buy Savings</h1>
        <div class="w-10"></div>
        <!-- Spacer -->
      </div>
    </div>
  </div>

  <!-- Instructions -->
  <div class="px-4 py-4">
    <p class="text-sm text-gray-600 text-center">
      Save money by joining group purchases with your flatmates
    </p>
  </div>

  <!-- Loading State -->
  {#if loading}
    <div class="px-4 py-8 text-center">
      <div
        class="animate-spin rounded-full h-8 w-8 border-b-2 border-green-600 mx-auto"
      ></div>
      <p class="text-gray-500 mt-2">Loading savings...</p>
    </div>
  {/if}

  <!-- Error State -->
  {#if error && !loading}
    <div class="text-center py-12 px-4">
      <div
        class="w-24 h-24 mx-auto mb-4 bg-red-100 rounded-full flex items-center justify-center"
      >
        <svg
          class="w-12 h-12 text-red-400"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.464 0L4.732 16.5c-.77.833.192 2.5 1.732 2.5z"
          />
        </svg>
      </div>
      <h3 class="text-lg font-medium text-gray-900 mb-2">
        Error loading savings
      </h3>
      <p class="text-gray-500 mb-4">
        There was a problem fetching your savings data
      </p>
      <button
        class="bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded-lg transition-colors duration-200"
        on:click={loadSavings}
      >
        Try Again
      </button>
    </div>
  {/if}

  <!-- Savings List -->
  {#if !loading && !error && suggestions.length > 0}
    <div class="px-4 space-y-4 pb-20">
      {#each suggestions as suggestion (suggestion.base_name)}
        <div class="bg-white rounded-xl shadow-sm overflow-hidden">
          <!-- Group Buy Suggestion -->
          <div class={`p-4 rounded-xl transition-colors duration-300 ${
            isSelected(suggestion.base_name)
              ? 'bg-gradient-to-r from-green-50 to-emerald-50'
              : 'bg-red-50'
          }`}>
            <div class="flex items-center space-x-2 mb-3">
              <svg
                class={`w-7 h-7 ${isSelected(suggestion.base_name) ? 'text-green-600' : 'text-gray-500'}`}
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13l-1.3 6.5A1 1 0 007 21h10a1 1 0 001-.87L19 13M7 13l1.5-7.5M10 19a1 1 0 11-2 0 1 1 0 012 0zm8 0a1 1 0 11-2 0 1 1 0 012 0z"
                />
              </svg>

              <h4 class={`text-base font-semibold ${isSelected(suggestion.base_name) ? 'text-green-800' : 'text-gray-500'}`}>
                Your Current Selection
              </h4>
            </div>

            <!-- User-line list -->
            {#each suggestion.user_shopping_list_items as line, i (line.product_id)}
              <div class="bg-white rounded-lg p-3 mb-4">
                <div class="flex items-center space-x-3">
                  <!-- Left icon -->
                  <div class={`w-10 h-10 rounded-lg flex items-center justify-center ${
                    isSelected(suggestion.base_name) ? 'bg-green-100' : 'bg-gray-100'
                  }`}>
                    <svg
                      class="w-5 h-5 text-green-600"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        stroke-width="2"
                        d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"
                      />
                    </svg>
                  </div>

                  <!-- Product & quantity -->
                  <div class="flex-1">
                    <p class="text-sm font-medium text-gray-900">
                      {line.product_name}
                    </p>
                    <p class="text-xs text-gray-500">Qty {line.quantity}</p>
                  </div>

                  <!-- Price -->
                  <div class="text-center min-w-[60px]">
                    <p class="text-s font-bold text-gray-900 leading-snug line-through decoration-green-800">
                      £{line.subtotal.toFixed(2)}
                    </p>
                    <p class={`text-xs ${isSelected(suggestion.base_name) ? 'text-green-700' : 'text-gray-500'}`}>
                      Subtotal
                    </p>
                  </div>
                  
                </div>
              </div>
            {/each}
            <div class="flex items-center space-x-2 mb-3">
              <svg
              class={`w-7 h-7 ${isSelected(suggestion.base_name) ? 'text-green-600' : 'text-gray-500'}`}
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M17 20h5v-2a3 3 0 00-5.196-2.196M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.196-2.196M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
                />
              </svg>
              <div class="flex-1">
                <!-- Line 1 -->
                <h4 class={`text-base font-semibold ${isSelected(suggestion.base_name) ? 'text-green-800' : 'text-gray-500'}`}>
                  Suggested Group Buy
                </h4>

                <!-- Line 2 -->
                <p class="text-sm text-gray-600">
                  With&nbsp;
                  {#each suggestion.sharer_usernames as sharer, i (sharer)}
                    {sharer}{#if i < suggestion.sharer_shopping_list_id.length - 1},&nbsp;{/if}
                  {/each}
                </p>
              </div>
            </div>

            <!-- Bulk Product Info -->
            <div class="bg-white rounded-lg p-3 mb-4">
              <div class="flex items-center gap-2">
                <!-- Icon -->
                <div class={`w-10 h-10 rounded-lg flex items-center justify-center ${
                  isSelected(suggestion.base_name) ? 'bg-green-100' : 'bg-gray-100'
                }`}>
                  <svg class="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                          d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"/>
                  </svg>
                </div>
            
                <!-- Product info -->
                <div class="flex-1">
                  <p class="text-sm font-medium text-gray-900">
                    {suggestion.bulk_sku_name}
                  </p>
                  <p class="text-xs text-gray-500">Qty 1</p>
                </div>
            
                <!-- Group Price -->
                <div class="flex flex-col items-center min-w-[60px] text-center">
                  <p class="text-sm font-semibold text-gray-900 leading-none">£{suggestion.bulk_cost}</p>
                  <p class="text-xs text-gray-500 leading-tight">Group<br />Price</p>
                </div>
            
                <!-- Arrow -->
                <div class="text-gray-400 text-sm px-0.5">→</div>
            
                <!-- Your Share -->
                <div class="flex flex-col items-center min-w-[50px] text-center">
                  <p class="text-sm font-medium text-gray-900 leading-none">{calculateMyProportion(suggestion)}</p>
                  <p class="text-xs text-gray-500 leading-tight">Your<br />Share</p>
                </div>
            
                <!-- Equals -->
                <div class="text-gray-400 text-sm px-0.5">=</div>
            
                <!-- You Pay -->
                <div class="flex flex-col items-center min-w-[60px] text-center">
                  <p class={`text-s font-bold leading-none ${isSelected(suggestion.base_name) ? 'text-green-700' : 'text-black'}`}>
                    £{calculateMyShare(suggestion)}
                  </p>
                  <p class={`text-xs leading-tight ${isSelected(suggestion.base_name) ? 'text-green-800' : 'text-gray-500'}`}>
                    You Pay
                  </p>
                </div>
              </div>
            </div>            
            
            


            <!-- ONE flex row ---------------------------------------------------------->
            <div class="pt-2 flex items-center">
              <!-- left-hand pair (text + value) -->
              <div class="flex items-center gap-1">
                {#if isSelected(suggestion.base_name)}
                  <span class="text-base font-semibold text-green-800">
                    Your savings: <span class="font-bold text-green-800">£{suggestion.user_savings}</span>
                  </span>
                {:else}
                <div class="text-base font-semibold text-red-700">
                  Missed Savings: <span class="font-bold">£{suggestion.user_savings}</span>
                </div>
                {/if}
              </div>
              

              <!-- right-hand tick button --------------------------------------------->
              <label
                class="ml-auto flex items-center gap-2 cursor-pointer select-none"
              >
              <span class={`text-base font-semibold ${isSelected(suggestion.base_name) ? 'text-green-800' : 'text-gray-500'}`}>
                Accept&nbsp;Group&nbsp;Buy
              </span>

                <input
                  type="checkbox"
                  value={suggestion.base_name}
                  bind:group={selected}
                  class="h-5 w-5 rounded-none border-2 border-gray-400
                        accent-green-600 focus:outline-none
                        focus:ring-2 focus:ring-offset-2 focus:ring-green-500"
                />
              </label>
            </div>
          </div>
        </div>
      {/each}
      <div
        class="p-4 shadow-sm bg-gradient-to-r from-green-200 to-teal-100 rounded-lg"
      >
        <!-- one horizontal row ------------------------------------------------>
        <div class="flex items-center flex-wrap gap-x-4 justify-between">
          <!-- text + amount stay glued together -->
          <div class="flex items-baseline gap-1">
            <h4 class="text-lg font-semibold text-green-800">
              Total&nbsp;Savings
            </h4>
            <p class="text-xl font-bold text-green-600">
              £{totalSavings.toFixed(2)}
            </p>
          </div>

          <!-- confirm button pushed all the way right -->
          <button
            class="sm:mt-0 bg-green-600 hover:bg-green-700
                   text-white font-semibold py-2 px-4 rounded-lg
                   transition-colors duration-200"
            on:click={() => confirmGroupBuy()}
          >
            Confirm&nbsp;Group&nbsp;Buys
          </button>
        </div>
      </div>
    </div>
  {/if}

  <!-- No Savings State -->
  {#if !loading && !error && suggestions.length === 0}
    <div class="text-center py-12 px-4">
      <div
        class="w-24 h-24 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center"
      >
        <svg
          class="w-12 h-12 text-gray-400"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1"
          />
        </svg>
      </div>
      <h3 class="text-lg font-medium text-gray-900 mb-2">
        No savings available
      </h3>
      <p class="text-gray-500">
        There are no group buy opportunities at the moment
      </p>
    </div>
  {/if}
</div>
