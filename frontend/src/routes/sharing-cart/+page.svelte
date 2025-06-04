<script>
    import { goto } from "$app/navigation";
    import { base } from "$app/paths";
    import { acceptedSavings, basketId, baseURL} from "$lib/stores" 
    import { onMount } from 'svelte';

    // Mocked cart data
    let cart = {
      id: 1,
      name: "Shopping Cart 1",
      freeDeliveryThreshold: 40.00,
      currentTotal: 48.73,
      pickupVolunteer: "Volunteer",
      orderDate: "2025-05-20",
      
    };
    let user_basket = [];
    let filteredBasket = [];
    let participants = [];
    onMount(async () => {
      user_basket = await getItemsInBasket($basketId);
      console.log("Original user_basket:", user_basket);
      
      const filteredBasket = user_basket.filter(item => 
        !$acceptedSavings.some(suggestion => 
            suggestion.user_basket_items.some(basketItem => 
                basketItem.basket_item_id === item.id
            )
        )
      );
      
      console.log("Filtered basket:", filteredBasket);
      const filteredBasketWithSharedItems = [
      ...filteredBasket,
      ...$acceptedSavings.map(suggestion => ({
        id: suggestion.bulk_sku_id,
        quantity: 1, // TODO: this is hard coded to 1 because most of the time we combine into a single large order
        unit_price: suggestion.user_share_of_bulk_cost,
        is_shared: true,
        product: {
          id: suggestion.bulk_sku_id,
          base_name: suggestion.bulk_sku_name,
          unit_quantity: suggestion.user_units,
          unit_label: suggestion.unit_label,
          base_price: suggestion.user_share_of_bulk_cost
        }
      }))
      ];      // Calculate total for the participant
      console.log(filteredBasketWithSharedItems)
      const participantTotal = filteredBasketWithSharedItems.reduce((sum, item) => {
        return sum + (parseFloat(item.unit_price) * item.quantity);
      }, 0);
      participants = [{
        name: "Me", 
        items: filteredBasketWithSharedItems,
        total: filteredBasketWithSharedItems.reduce((sum, item) => sum + (parseFloat(item.unit_price) * item.quantity), 0)
      }];

      cart = cart;

    });
    async function getItemsInBasket(basketId) {
      const response = await fetch(`${baseURL}/baskets/${basketId}/items`)
      return await response.json();
    
    }
    // Helpers
    function formatDate(d) {
      const date = new Date(d);
      return date.toLocaleDateString("en-GB", {
        day: "2-digit",
        month: "numeric",
        weekday: "short"
      });
    }
  
    // threshold flag
    $: thresholdMet = cart.currentTotal >= cart.freeDeliveryThreshold;

    function goBack() {
      window.history.back();
    }
    function openGuide() {
      goto("/sharing-guide")
    }
  </script>
  
  <div class="min-h-screen bg-gray-50 pb-24">
    <!-- Header -->
    <div class="bg-white shadow-sm sticky top-0 z-10">
      <div class="px-4 py-4 flex items-center">
        <button on:click={goBack} class="p-2">
          <svg class="w-6 h-6 text-gray-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
          </svg>
        </button>
        <h1 class="flex-1 text-center text-lg font-semibold text-gray-900">
          View Overall Shopping Cart
        </h1>
        <div class="w-6"></div>
      </div>
    </div>
  
    <!-- Cart Summary -->
    <div class="bg-white rounded-xl shadow p-4 mx-4 mt-4">
      <h2 class="text-base font-medium text-gray-900 mb-2">{cart.name}</h2>
  
      <p class="text-sm">
        <span class="{ thresholdMet ? 'text-green-600' : 'text-red-600' } font-medium">
          £{cart.freeDeliveryThreshold.toFixed(2)} for free delivery
        </span>
        <span class="text-gray-600"> – {thresholdMet ? 'target met' : '£' + (cart.freeDeliveryThreshold - cart.currentTotal).toFixed(2) + ' to go'}</span>
      </p>
  
      <div class="flex items-center space-x-2 mt-2">
        <span class="text-sm text-gray-600">Pickup:</span>
        <span class="px-3 py-1 bg-pink-50 text-pink-600 rounded-lg font-medium">{cart.pickupVolunteer}</span>
      </div>
  
      <p class="text-sm text-gray-500 mt-2">
        Order date: {formatDate(cart.orderDate)}
      </p>
      <p class="text-sm text-gray-700 font-medium mt-1">
        Shopping Cart total: £{cart.currentTotal.toFixed(2)}
      </p>
    </div>
  
    <!-- Each Participant’s personal basket -->
    <div class="space-y-4 px-4 mt-6">
      {#each participants as p}
        <div class="bg-white rounded-xl shadow p-4">
          <h3 class="font-medium text-gray-800 mb-2">{p.name}</h3>
  
          {#if p.items.length > 0}
            <ul class="space-y-1">
              {#each p.items as item}
                <li class="flex justify-between text-gray-700">
                  <span> 
                  {item.quantity} x {item.product.base_name} ({item.product.unit_quantity}{item.product.unit_label})
                  {#if item.is_shared} - Shared{/if}
                </span>
                  <span>£{(parseFloat(item.unit_price) * item.quantity).toFixed(2)}</span>
                </li>
              {/each}
            </ul>
          {:else}
            <p class="text-sm text-gray-500">No personal items</p>
          {/if}
  
          <div class="border-t border-gray-200 pt-2 mt-2 flex justify-between font-semibold">
            <span>Individual total:</span>
            <span>£{p.total.toFixed(2)}</span>
          </div>
        </div>
      {/each}
    </div>
  
  
  
    <!-- Sharing Guide Button -->
    <div class="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 px-4 py-4">
      <button
        on:click={openGuide}
        class="w-full py-3 bg-pink-600 hover:bg-pink-700 text-white font-medium rounded-lg transition"
      >
        Sharing Guide
      </button>
    </div>
  </div>
  