<script>
  import { onMount } from 'svelte';

  // Sample shopping carts data - replace with actual API call to your Django backend
  let shoppingCarts = [
    {
      id: 1,
      name: "Cart 1",
      orderDate: "2025-05-30",
      currentTotal: 47.23,
      hasFreeDelivery: true,
      potentialSavings: 8.50
    },
    {
      id: 2,
      name: "Cart 2",
      orderDate: "2025-05-31",
      currentTotal: 23.89,
      hasFreeDelivery: false,
      potentialSavings: 15.25
    },
    {
      id: 3,
      name: "Cart 3",
      orderDate: "2025-06-01",
      currentTotal: 65.41,
      hasFreeDelivery: true,
      potentialSavings: 12.30
    },
    {
      id: 4,
      name: "Cart 4",
      orderDate: "2025-06-02",
      currentTotal: 31.76,
      hasFreeDelivery: false,
      potentialSavings: 22.10
    },
    {
      id: 5,
      name: "Cart 5",
      orderDate: "2025-06-03",
      currentTotal: 89.15,
      hasFreeDelivery: true,
      potentialSavings: 5.75
    }
  ];

  function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric',
      year: 'numeric'
    });
  }

  function handleAddToCart(cartId) {
    console.log('Adding to cart:', cartId);
    alert(`Joining shopping cart ${cartId}! Redirecting to add your items...`);
    // Navigate to add items page
    // window.location.href = `/add-to-cart/${cartId}`;
  }

  function handleCreateNewCart() {
    console.log('Creating new cart');
    alert('Creating new shopping cart! Redirecting...');
    // Navigate to create cart page
    // window.location.href = '/create-cart';
  }
</script>

<div class="min-h-screen bg-gray-50 pb-20">
  <!-- Header -->
  <div class="bg-white shadow-sm sticky top-0 z-10">
    <div class="px-4 py-4">
      <div class="flex items-center justify-between">
        <button class="p-2 -ml-2">
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
          </svg>
        </button>
        <h1 class="text-lg font-semibold text-gray-900">Flat Shopping Carts</h1>
        <button class="p-2 -mr-2" on:click={handleCreateNewCart}>
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
          </svg>
        </button>
      </div>
    </div>
  </div>

  <!-- Instructions -->
  <div class="px-4 py-4">
    <p class="text-sm text-gray-600 text-center">Join existing shopping carts to save on delivery and bulk discounts</p>
  </div>

  <!-- Shopping Carts List -->
  <div class="px-4 space-y-4">
    {#each shoppingCarts as cart (cart.id)}
      <div class="bg-white rounded-xl shadow-sm p-4 transition-all duration-200 hover:shadow-md">
        <!-- Header Row -->
        <div class="flex items-center justify-between mb-3">
          <div class="flex items-center space-x-3">
            <div class="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
              <svg class="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6.28"/>
              </svg>
            </div>
            <div>
              <h3 class="text-base font-medium text-gray-900">{cart.name}</h3>
            </div>
          </div>
          <div class="text-right">
            <p class="text-sm text-gray-500">Order by</p>
            <p class="text-sm font-medium text-gray-900">{formatDate(cart.orderDate)}</p>
          </div>
        </div>

        <!-- Details Row -->
        <div class="grid grid-cols-3 gap-4 mb-4">
          <!-- Current Total -->
          <div class="text-center">
            <p class="text-xs text-gray-500 mb-1">Current Total</p>
            <p class="text-lg font-semibold text-gray-900">${cart.currentTotal.toFixed(2)}</p>
          </div>

          <!-- Free Delivery -->
          <div class="text-center">
            <p class="text-xs text-gray-500 mb-1">Free Delivery</p>
            <div class="flex items-center justify-center">
              {#if cart.hasFreeDelivery}
                <div class="flex items-center space-x-1 text-green-600">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/>
                  </svg>
                  <span class="text-sm font-medium">Yes</span>
                </div>
              {:else}
                <div class="flex items-center space-x-1 text-red-500">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
                  </svg>
                  <span class="text-sm font-medium">No</span>
                </div>
              {/if}
            </div>
          </div>

          <!-- Potential Savings -->
          <div class="text-center">
            <p class="text-xs text-gray-500 mb-1">Potential Savings</p>
            <p class="text-lg font-semibold text-green-600">${cart.potentialSavings.toFixed(2)}</p>
          </div>
        </div>

        <!-- Action Button -->
        <button 
          class="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200 shadow-sm"
          on:click={() => handleAddToCart(cart.id)}
        >
          Add to This Cart
        </button>
      </div>
    {/each}

    {#if shoppingCarts.length === 0}
      <div class="text-center py-12">
        <div class="w-24 h-24 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center">
          <svg class="w-12 h-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6.28"/>
          </svg>
        </div>
        <h3 class="text-lg font-medium text-gray-900 mb-2">No shopping carts available</h3>
        <p class="text-gray-500 mb-4">Be the first to create a shopping cart for your flat</p>
        <button 
          class="bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-6 rounded-lg transition-colors duration-200"
          on:click={handleCreateNewCart}
        >
          Create New Cart
        </button>
      </div>
    {/if}
  </div>

  <!-- Create New Cart FAB (alternative option) -->
  <div class="fixed bottom-6 right-6 z-50">
    <button 
      class="w-14 h-14 bg-green-600 hover:bg-green-700 text-white rounded-full shadow-lg hover:shadow-xl transition-all duration-200 flex items-center justify-center"
      on:click={handleCreateNewCart}
    >
      <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
      </svg>
    </button>
  </div>
</div>

<style>
  /* Additional custom styles if needed */
</style>