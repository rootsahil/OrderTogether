<script>
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';

  // const baseURL = "https://drp54-f80fd876ffe7.herokuapp.com"
  const baseURL = "http://localhost:8000"

  // Sample cart data - replace with actual API call to your Django backend
  let cartItems = [];

  // let cartItems = [
  //   {
  //     id: 1,
  //     title: "Fresh Bananas",
  //     price: 3.99,
  //     image: "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400&h=400&fit=crop&crop=center",
  //     quantity: 2
  //   },
  //   {
  //     id: 2,
  //     title: "Organic Apples",
  //     price: 5.49,
  //     image: "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400&h=400&fit=crop&crop=center",
  //     quantity: 1
  //   },
  //   {
  //     id: 3,
  //     title: "Whole Grain Bread",
  //     price: 4.25,
  //     image: "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400&h=400&fit=crop&crop=center",
  //     quantity: 1
  //   },
  //   {
  //     id: 4,
  //     title: "Greek Yogurt",
  //     price: 6.99,
  //     image: "https://images.unsplash.com/photo-1488477181946-6428a0291777?w=400&h=400&fit=crop&crop=center",
  //     quantity: 3
  //   }
  // ];

  onMount(
    async () => {
      try {
        const response = await fetch(`${baseURL}/baskets/`);
        if (!response.ok) throw new Error('Failed to fetch baskets');

        const data = await response.json();
        cartItems = data; // Assuming the API returns an array of cart items
      } catch (error) {
        console.error('Error fetching baskets:', error);
      }
    }
  )

  // Calculate total
  $: totalCost = cartItems.reduce((sum, item) => sum + (item.price * item.quantity), 0);

  function handleCheckout() {
    goto("/sharing-confirmation")
  }

  function updateQuantity(itemId, newQuantity) {
    if (newQuantity <= 0) {
      cartItems = cartItems.filter(item => item.id !== itemId);
    } else {
      cartItems = cartItems.map(item => 
        item.id === itemId ? { ...item, quantity: newQuantity } : item
      );
    }
  }

  function removeItem(itemId) {
    cartItems = cartItems.filter(item => item.id !== itemId);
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
        <h1 class="text-lg font-semibold text-gray-900">Shopping Cart</h1>
        <div class="w-6"></div>
      </div>
    </div>
  </div>

  <!-- Cart Items -->
  <div class="px-4 py-6 space-y-4">
    {#each cartItems as item (item.id)}
      <div class="bg-white rounded-xl shadow-sm p-2 transition-all duration-200">
        <div class="flex items-center space-x-4">
          <!-- Product Image -->
          <div class="flex-shrink-0">
            <img 
              src={item.image} 
              alt={item.title}
              class="w-20 h-20 rounded-lg object-cover bg-gray-100"
            />
          </div>
          
          <!-- Product Details -->
          <div class="flex-1 min-w-0">
            <div class="mb-3">
                <h3 class="text-base font-medium text-gray-900 mb-1">{item.title}</h3>
                <p class="text-sm text-gray-500">${item.price.toFixed(2)} each</p>
                <p class="text-lg font-semibold text-green-600">${(item.price * item.quantity).toFixed(2)} total</p>
            </div>
          </div>
          <!-- Quantity Controls -->
            <div class="flex items-center justify-between">
              <div class="flex items-center space-x-3 bg-gray-100 rounded-lg p-1">
                <button 
                  class="w-4 h-4 rounded-md bg-white shadow-sm flex items-center align-middle justify-center text-gray-600 hover:bg-gray-50 transition-colors"
                  on:click={() => updateQuantity(item.id, item.quantity - 1)}
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 12H4"/>
                  </svg>
                </button>
                <span class="w-4 text-center font-medium text-gray-900">{item.quantity}</span>
                <button 
                  class="w-4 h-4 rounded-md bg-white shadow-sm flex items-center justify-center text-gray-600 hover:bg-gray-50 transition-colors"
                  on:click={() => updateQuantity(item.id, item.quantity + 1)}
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"/>
                  </svg>
                </button>
              </div>

            </div>
            <div class="flex self-start items-center justify-between">
                              
              <!-- Remove Button -->
              <button 
                class="p-2 text-red-500 hover:bg-red-50 rounded-lg transition-colors self-start"
                on:click={() => removeItem(item.id)}
              >
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                </svg>
              </button>
            </div>
        </div>
      </div>
    {/each}

    {#if cartItems.length === 0}
      <div class="text-center py-12">
        <div class="w-24 h-24 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center">
          <svg class="w-12 h-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6.28"/>
          </svg>
        </div>
        <h3 class="text-lg font-medium text-gray-900 mb-2">Your cart is empty</h3>
        <p class="text-gray-500">Add some groceries to get started</p>
      </div>
    {/if}
  </div>

  <!-- Bottom Summary and Checkout -->
  {#if cartItems.length > 0}
    <div class="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 px-4 py-4 shadow-lg">
      <div class="space-y-4">
        <!-- Total -->
        <div class="flex items-center justify-between">
          <span class="text-lg font-medium text-gray-900">Total</span>
          <span class="text-2xl font-bold text-gray-900">${totalCost.toFixed(2)}</span>
        </div>
        
        <!-- Checkout Button -->
        <button 
          class="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-4 px-6 rounded-xl transition-colors duration-200 shadow-sm"
          on:click={handleCheckout}
        >
          Proceed to Checkout
        </button>
      </div>
    </div>
  {/if}
</div>

<style>
  /* Additional custom styles if needed */
</style>