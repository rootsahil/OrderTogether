<script>
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';

  // const baseURL = "https://drp54-f80fd876ffe7.herokuapp.com"
  const baseURL = "http://localhost:8000";
  
  // Get cart ID from URL parameters with fallback
  $: cartId = $page?.params?.cartId 
  
  // Fallback function for extracting ID from URL
  function getCartIdFromUrl() {
    if (typeof window !== 'undefined') {
      const path = window.location.pathname;
      const matches = path.match(/\/savings\/(\d+)/);
      return matches ? matches[1] : null;
    }
    return null;
  }
  
  // Debug logging
  $: console.log('Page object:', $page);
  $: console.log('Page params:', $page?.params);
  $: console.log('Cart ID:', cartId);
  
  let suggestions = [];
  let loading = true;
  let error = false;

  onMount(() => {
    loadSavings();
  });

  function goBack() {
    goto('/'); // or wherever you want to navigate back to
  }

  function formatCurrency(amount) {
    return `$${amount.toFixed(2)}`;
  }

  function generateProductImage(productName) {
    const colors = ['bg-red-200', 'bg-blue-200', 'bg-green-200', 'bg-yellow-200', 'bg-purple-200', 'bg-pink-200'];
    const colorIndex = productName.length % colors.length;
    return colors[colorIndex];
  }

  async function loadSavings() {
    if (!cartId) {
      console.error('No cart ID found in URL');
      loading = false;
      error = true;
      return;
    }

    try {
      const response = await fetch(`${baseURL}/shared-carts/${cartId}/suggestions/`);
      
      if (!response.ok) {
        throw new Error('Failed to fetch savings');
      }

      suggestions = await response.json();
      loading = false;
    } catch (err) {
      console.error('Error fetching savings:', err);
      loading = false;
      error = true;
    }
  }

  async function acceptGroupBuy(baseName) {
    try {
      const response = await fetch(`${baseURL}/shared-carts/${cartId}/rebuild/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ base_name: baseName })
      });

      if (!response.ok) {
        throw new Error('Failed to accept group buy');
      }

      alert(`Successfully joined the group buy for ${baseName}!`);
      // Reload suggestions
      await loadSavings();
    } catch (err) {
      console.error('Error accepting group buy:', err);
      alert('Failed to join group buy. Please try again.');
    }
  }

  function calculateMyShare(suggestion) {
    const totalIndividualCost = suggestion.individual_lines.reduce((sum, line) => sum + line.subtotal, 0);
    return (suggestion.bulk_cost * totalIndividualCost) / suggestion.normal_cost;
  }

  function calculateTotalIndividualCost(suggestion) {
    return suggestion.individual_lines.reduce((sum, line) => sum + line.subtotal, 0);
  }
</script>

<div class="bg-gray-50 min-h-screen">
  <!-- Header -->
  <div class="bg-white shadow-sm sticky top-0 z-10">
    <div class="px-4 py-4">
      <div class="flex items-center justify-between">
        <button class="p-2 -ml-2" on:click={goBack}>
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
          </svg>
        </button>
        <h1 class="text-lg font-semibold text-gray-900">Potential Savings</h1>
        <div class="w-10"></div> <!-- Spacer -->
      </div>
    </div>
  </div>

  <!-- Instructions -->
  <div class="px-4 py-4">
    <p class="text-sm text-gray-600 text-center">Save money by joining group purchases with your flatmates</p>
  </div>

  <!-- Loading State -->
  {#if loading}
    <div class="px-4 py-8 text-center">
      <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-green-600 mx-auto"></div>
      <p class="text-gray-500 mt-2">Loading savings...</p>
    </div>
  {/if}

  <!-- Error State -->
  {#if error && !loading}
    <div class="text-center py-12 px-4">
      <div class="w-24 h-24 mx-auto mb-4 bg-red-100 rounded-full flex items-center justify-center">
        <svg class="w-12 h-12 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.464 0L4.732 16.5c-.77.833.192 2.5 1.732 2.5z"/>
        </svg>
      </div>
      <h3 class="text-lg font-medium text-gray-900 mb-2">Error loading savings</h3>
      <p class="text-gray-500 mb-4">There was a problem fetching your savings data</p>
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
          <!-- Individual Items Section -->
          <div class="p-4 border-b border-gray-100">
            <h3 class="text-lg font-semibold text-gray-900 mb-3">{suggestion.base_name}</h3>
            <div class="space-y-3">
              {#each suggestion.individual_lines as line, index (`${suggestion.base_name}-${line.product_id}-${index}`)}
                <div class="flex items-center space-x-3">
                  <!-- Product Image Placeholder -->
                  <div class="w-12 h-12 {generateProductImage(line.product_name)} rounded-lg flex items-center justify-center flex-shrink-0">
                    <span class="text-xs font-medium text-gray-600">{line.product_name.charAt(0).toUpperCase()}</span>
                  </div>
                  
                  <!-- Product Info -->
                  <div class="flex-1 min-w-0">
                    <p class="text-sm font-medium text-gray-900 truncate">{line.product_name}</p>
                    <p class="text-xs text-gray-500">Qty: {line.quantity}</p>
                  </div>
                  
                  <!-- Price -->
                  <div class="text-right">
                    <p class="text-sm font-semibold text-gray-900">{formatCurrency(line.subtotal)}</p>
                  </div>
                </div>
              {/each}
            </div>
          </div>

          <!-- Group Buy Suggestion -->
          <div class="p-4 bg-gradient-to-r from-green-50 to-emerald-50">
            <div class="flex items-center space-x-2 mb-3">
              <svg class="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.196-2.196M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.196-2.196M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"/>
              </svg>
              <h4 class="text-base font-semibold text-green-800">Suggested Group Buy</h4>
            </div>

            <!-- Group Members -->
            <div class="mb-4">
              <p class="text-xs text-green-700 mb-2">Group Members:</p>
              <div class="flex items-center space-x-2">
                {#each suggestion.individual_lines as line, index (`${suggestion.base_name}-member-${index}`)}
                  <div class="w-8 h-8 bg-green-200 rounded-full flex items-center justify-center">
                    <span class="text-xs font-medium text-green-800">U{index + 1}</span>
                  </div>
                {/each}
                <span class="text-xs text-green-700 ml-2">{suggestion.individual_lines.length} member{suggestion.individual_lines.length > 1 ? 's' : ''}</span>
              </div>
            </div>

            <!-- Bulk Product Info -->
            <div class="bg-white rounded-lg p-3 mb-4">
              <div class="flex items-center space-x-3">
                <div class="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
                  <svg class="w-5 h-5 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"/>
                  </svg>
                </div>
                <div class="flex-1">
                  <p class="text-sm font-medium text-gray-900">{suggestion.bulk_sku_name}</p>
                  <p class="text-xs text-gray-500">Total: {suggestion.total_units} {suggestion.unit_label}</p>
                </div>
                <div class="text-right">
                  <p class="text-sm font-semibold text-gray-900">{formatCurrency(suggestion.bulk_cost)}</p>
                  <p class="text-xs text-green-600">Bulk Price</p>
                </div>
              </div>
            </div>

            <!-- Cost Breakdown -->
            <div class="space-y-2 mb-4">
              <div class="flex justify-between text-sm">
                <span class="text-gray-600">Your current cost:</span>
                <span class="font-medium">{formatCurrency(calculateTotalIndividualCost(suggestion))}</span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-gray-600">Your share of bulk order:</span>
                <span class="font-medium">{formatCurrency(calculateMyShare(suggestion))}</span>
              </div>
              <div class="border-t border-green-200 pt-2 flex justify-between">
                <span class="text-base font-semibold text-green-800">Your savings:</span>
                <span class="text-base font-bold text-green-600">{formatCurrency(suggestion.savings)}</span>
              </div>
            </div>

            <!-- Accept Button -->
            <button 
              class="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200 shadow-sm"
              on:click={() => acceptGroupBuy(suggestion.base_name)}
            >
              Accept Group Buy - Save {formatCurrency(suggestion.savings)}
            </button>
          </div>
        </div>
      {/each}
    </div>
  {/if}

  <!-- No Savings State -->
  {#if !loading && !error && suggestions.length === 0}
    <div class="text-center py-12 px-4">
      <div class="w-24 h-24 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center">
        <svg class="w-12 h-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1"/>
        </svg>
      </div>
      <h3 class="text-lg font-medium text-gray-900 mb-2">No savings available</h3>
      <p class="text-gray-500">There are no group buy opportunities at the moment</p>
    </div>
  {/if}
</div>