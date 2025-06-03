<script>
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';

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
  //     quantity: 2,
  //     canShare: false
  //   },
  //   {
  //     id: 2,
  //     title: "Organic Apples",
  //     price: 5.49,
  //     image: "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400&h=400&fit=crop&crop=center",
  //     quantity: 1,
  //     canShare: true
  //   },
  //   {
  //     id: 3,
  //     title: "Whole Grain Bread",
  //     price: 4.25,
  //     image: "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400&h=400&fit=crop&crop=center",
  //     quantity: 1,
  //     canShare: false
  //   },
  //   {
  //     id: 4,
  //     title: "Greek Yogurt",
  //     price: 6.99,
  //     image: "https://images.unsplash.com/photo-1488477181946-6428a0291777?w=400&h=400&fit=crop&crop=center",
  //     quantity: 3,
  //     canShare: true
  //   }
  // ];

  onMount(async () => {
    try {
      const response = await fetch(`"${baseURL}/baskets/"`);
      if (!response.ok) throw new Error('Failed to fetch baskets');

      const data = await response.json();
      cartItems = data; // Assuming the API returns an array of cart items
    } catch (error) {
      console.error('Error fetching baskets:', error);
    }
  });

  // Calculate total
  $: totalCost = cartItems.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    function toggleSharing(itemId) {
        const index = cartItems.findIndex(item => item.id === itemId);
        if (index !== -1) {
            cartItems[index].canShare = !cartItems[index].canShare;
            cartItems = [...cartItems]; // reassign to trigger reactivity
        }
        console.log(cartItems)
    }

  function handleContinue() {
    goto("/carts")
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
        <h1 class="text-lg font-semibold text-gray-900">Sharing Preferences</h1>
        <div class="w-6"></div>
      </div>
    </div>
  </div>

  <!-- Instructions -->
  <div class="px-4 py-4">
    <p class="text-sm text-gray-600 text-center">Select items you are open to sharing with others</p>
  </div>


  <!-- Cart Items -->
  <div class="px-4 space-y-4">
    {#each cartItems as item (item.id)}
      <div class="bg-white rounded-xl shadow-sm p-4 transition-all duration-200">
        <div class="flex items-start space-x-4">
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
            <h3 class="text-base font-medium text-gray-900 mb-1">{item.title}</h3>
            <div class="flex items-center justify-between">
              <!-- Price Information -->
              <div>
                <p class="text-sm text-gray-500">${item.price.toFixed(2)} each</p>
                <p class="text-sm text-gray-400">Qty: {item.quantity}</p>
                <p class="text-lg font-semibold text-green-600">${(item.price * item.quantity).toFixed(2)} total</p>
              </div>
              
              <!-- Sharing Checkbox -->
              <div class="flex items-center">
                <label class="flex items-center cursor-pointer">
                  <input
                    type="checkbox"
                    checked={item.canShare}
                    on:change={() => toggleSharing(item.id)}
                    class="sr-only"
                  />
                  <div class="relative">
                    <div class="w-6 h-6 rounded-md border-2 border-gray-300 bg-white transition-all duration-200 {item.canShare ? 'border-green-500 bg-green-500' : 'hover:border-gray-400'}">
                      {#if item.canShare}
                        <svg class="w-4 h-4 text-white absolute top-0.5 left-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"/>
                        </svg>
                      {/if}
                    </div>
                  </div>
                </label>
              </div>
            </div>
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
        <h3 class="text-lg font-medium text-gray-900 mb-2">No items found</h3>
        <p class="text-gray-500">Go back to add items to your cart</p>
      </div>
    {/if}
  </div>

  <!-- Bottom Summary and Continue -->
  {#if cartItems.length > 0}
    <div class="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 px-4 py-4 shadow-lg z-50">
      <div class="space-y-4">
        <!-- Summary -->
        <div class="flex items-center justify-between text-sm text-gray-600">
          <span>{cartItems.filter(item => item.canShare).length} of {cartItems.length} items marked for sharing</span>
          <span class="text-lg font-bold text-gray-900">${totalCost.toFixed(2)} total</span>
        </div>
        
        <!-- Continue Button -->
        <button 
          class="w-full  bg-green-600 hover:bg-green-700 text-white font-semibold py-4 px-6 rounded-xl transition-colors duration-200 shadow-sm border-0"
          on:click={handleContinue}
        >
          Continue
        </button>
      </div>
    </div>
  {/if}
</div>

<style>
  /* Additional custom styles if needed */
</style>