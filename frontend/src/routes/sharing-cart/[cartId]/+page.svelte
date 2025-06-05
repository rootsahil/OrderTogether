<script>
    import { goto } from "$app/navigation";
    import { page } from "$app/state";
    import { base } from "$app/paths";
    import { acceptedSavings, basketId, baseURL, cart, userId} from "$lib/stores"
    import { get } from 'svelte/store';
    import { onMount } from 'svelte';
    $: cartId = page?.params?.cartId  
    let user_basket = [];
    let other_baskets = [];
    let participants = [];
    let showParticipants = false;
    let confirmed = false;

    $: myBasket = participants.find(p => p.id === $basketId);
    $: otherParticipants = participants.filter(p => p.id !== $basketId);

    onMount(async () => {
        const fetchedCart = await (await fetch(`${baseURL}/shared-carts/${cartId}/`)).json();
        cart.set(fetchedCart); // <-- this triggers reactivity

        console.log("CART:",$cart, "amount", $cart.total_amount);
        await createSharedViewForUser($basketId);
        const all_baskets = await (await fetch (`${baseURL}/shared-cart/${cartId}/baskets`)).json();
        other_baskets = all_baskets.filter(basket => basket.id != $basketId);
        console.log(other_baskets, $basketId);


        other_baskets.forEach(basket => {
          createSharedViewForUser(basket.id)
        });
        console.log("Participants:", participants);
        
        try {
          const res = await fetch(`${baseURL}/shared-carts/${cartId}/shared-items/`);
          if (!res.ok) throw new Error("Failed to fetch initial shared $cart items");

          const items = await res.json();

          console.log("🧺 Original SharedCartItems (before confirmation):");
          items.forEach(item => {
            const p = item.product;
            console.log(
              `${p.base_name} (${p.unit_quantity}${p.unit_label}) × ${item.quantity} @ £${item.unit_price}`
            );
          });
        } catch (err) {
          console.error("❌ Error loading original SharedCartItems:", err);
        }
    });
    async function getItemsInBasket(basketId) {
      const response = await fetch(`${baseURL}/baskets/${basketId}/items`)
      return await response.json();


    }

    async function rebuildSharedItemsFromAcceptedSavings() {
      const suggestions = get(acceptedSavings);

      for (const suggestion of suggestions) {
        const base_name = suggestion.base_name;
        if (!base_name) continue;

        try {
          const response = await fetch(`${baseURL}/shared-carts/${cartId}/rebuild/`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({ base_name })
          });

          if (!response.ok) {
            console.error(`❌ Failed to rebuild for ${base_name}:`, await response.text());
          } else {
            console.log(`✅ Rebuilt shared items for: ${base_name}`);
          }
        } catch (err) {
          console.error(`❌ Error rebuilding ${base_name}:`, err);
        }
      }

      // Fetch and log shared items after all rebuilds
      try {
        const sharedItems = await fetch(`${baseURL}/shared-carts/${cartId}/shared-items/`);
        const data = await sharedItems.json();
        console.log("🧺 Updated SharedCartItems:", data);
      } catch (err) {
        console.error("❌ Failed to fetch shared items:", err);
      }
    }
      async function handleConfirmOrder(){
        const response = await fetch(`${baseURL}/baskets/${$basketId}/`, {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({ "shared_cart": cartId})
        });

        if (!response.ok) {
          throw new Error('Failed to update $cart');
        }

        const data = await response.json();

        // 2. Rebuild shared items based on acceptedSavings
        await rebuildSharedItemsFromAcceptedSavings();

        console.log('Basket Updated:', data);

        confirmed = true;

        return data;
    }
    async function createSharedViewForUser(basketId){
      const basket = await(await fetch(`${baseURL}/baskets/${basketId}`)).json();
      const user_name = basket.user;
      user_basket = await getItemsInBasket(basketId);
      console.log(`Original user_basket ${user_name}:`, user_basket);
     
      const filteredBasket = user_basket.filter(item =>
        !$acceptedSavings.some(suggestion =>
            suggestion.other_basket_items.some(basketItemId=>
                basketItemId=== item.id
            )
        )
      );
     
      console.log("Filtered basket:", filteredBasket);
      const filteredBasketWithSharedItems = [
      ...filteredBasket,
      ...$acceptedSavings
      .filter(suggestion => suggestion.sharer_basket_id.includes(basketId) || basketId == suggestion.user_basket_id)
      .map(suggestion => ({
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
      ];    
      console.log("New basket:",filteredBasketWithSharedItems)


      // Calculate total for the participant
      const participantTotal = filteredBasketWithSharedItems.reduce((sum, item) => {
        return sum + (parseFloat(item.unit_price) * item.quantity);
      }, 0);
      participants.push({
        name: user_name,
        id: basketId,
        items: filteredBasketWithSharedItems,
        total: participantTotal,
      });


      participants = participants;
    }
    async function handleVolunteer(){
      console.log(`Adding user ${$userId}`)
      const res = await fetch(`${baseURL}/shared-carts/${cartId}/volunteers/add/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_id: $userId })
      })
      const data = await res.json()
      console.log("Added volunteer:", data)
    }
    function formatDate(d) {
      const date = new Date(d);
      return date.toLocaleDateString("en-GB", {
        day: "2-digit",
        month: "numeric",
        weekday: "short"
      });
    }
 
    // threshold flag
    $: thresholdMet = $cart ? $cart.total_amount >= $cart.free_delivery_threshold : false;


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
      <h2 class="text-base font-medium text-gray-900 mb-2">{$cart.name}</h2>
 
      <p class="text-sm">
        <span class="{ thresholdMet ? 'text-green-600' : 'text-red-600' } font-medium">
          £{($cart).free_delivery_threshold} for free delivery
        </span>
        <span class="text-gray-600"> – {thresholdMet ? 'target met' : '£' + ($cart.free_delivery_threshold - $cart.total_amount).toFixed(2) + ' to go'}</span>
      </p>
 
      <div class="flex items-center space-x-2 mt-2">
        <span class="text-sm text-gray-600">Pickup:</span>
        <button class="px-3 py-1 bg-pink-50 text-pink-600 rounded-lg font-medium" on:click={handleVolunteer}> Volunteer</button>
        
      </div>
 
      <p class="text-sm text-gray-500 mt-2">
        Order date: {formatDate($cart.order_date)}
      </p>
      <p class="text-sm text-gray-700 font-medium mt-1">
        Shopping Cart total: £{($cart.total_amount || 0).toFixed(2)}
      </p>

    </div>
    <!-- My Basket (always shown) -->
    {#if myBasket}
    <div class="bg-white rounded-xl shadow p-4 mx-4 mt-6">
      <h2 class="font-semibold text-gray-800 mb-2">{myBasket.name}</h2>

      {#if myBasket.items.length > 0}
        <ul class="space-y-1">
          {#each myBasket.items as item}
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
        <span>£{myBasket.total.toFixed(2)}</span>
      </div>
    </div>
    {/if}

 
    <!-- Each Participant’s personal basket -->
    <div class="px-4 mt-6">
      <button
        class="w-full text-left font-semibold text-gray-800 flex justify-between items-center py-3"
        on:click={() => showParticipants = !showParticipants}
        aria-label="Toggle participant section"
      >
        <span>See All Items In Cart</span>
        <svg
          class={`w-5 h-5 transition-transform duration-200 ${showParticipants ? 'rotate-180' : ''}`}
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M19 9l-7 7-7-7" />
        </svg>
      </button>
    
      {#if showParticipants}
        <div class="space-y-4 mt-4">
          {#each otherParticipants as p}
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
                    </li>
                  {/each}
                </ul>
              {:else}
                <p class="text-sm text-gray-500">No personal items</p>
              {/if}
            </div>
          {/each}
        </div>
      {/if}
    </div>
  

    <!-- Sharing Guide Button -->
  <div class="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 px-4 py-4">
    <div class="flex space-x-4"> 
      <button
        on:click={openGuide}
        class="flex-1 py-3 bg-pink-600 hover:bg-pink-700 text-white font-medium rounded-lg transition"
      >
        Sharing Guide
      </button>
    <!-- Confirm Button -->
      {#if !confirmed}
        <button
          on:click={handleConfirmOrder}
          class="flex-1 py-3 bg-green-600 hover:bg-green-700 text-white font-medium rounded-lg transition"
        >
          Confirm Order
        </button>
      {/if}
    </div>
  </div>
  </div>
 

