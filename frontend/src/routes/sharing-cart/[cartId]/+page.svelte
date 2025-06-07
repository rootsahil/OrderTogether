<script>
    import { goto } from "$app/navigation";
    import { page } from "$app/state";
    import { base } from "$app/paths";
    import { acceptedSavings, shoppingListId, cart, userId} from "$lib/stores"
    import { get } from 'svelte/store';
    import { baseURL } from "$lib/constants";
    import { onMount } from 'svelte';
    import AvatarRow from "$lib/AvatarRow.svelte";
    $: cartId = page?.params?.cartId  
    let user_shopping_list = [];
    let other_shopping_lists = [];
    let participants = [];
    let showParticipants = false;
    let confirmed = false;
    let toBeDeleted = [];
    let remainingSharedItems = [];
    let currentStep = 3; 
    const totalSteps = 4;
    const free_delivery_threshold = 40;


    $: myShoppingList = participants.find(p => p.id === $shoppingListId);
    $: otherParticipants = participants.filter(p => p.id !== $shoppingListId);
    $: sharedItemsCombined = [
      ...remainingSharedItems.map(item => ({
        product: item.product,
        quantity: item.quantity,
        is_shared: true
      })),
      ...$acceptedSavings.map(saving => ({
        product: {
          base_name: saving.base_name,
          unit_quantity: saving.bulk_sku_unit_quantity,
          unit_label: saving.unit_label
        },
        quantity: 1,
      }))
    ];

    onMount(async () => {
        const fetchedCart = await (await fetch(`${baseURL}/shared-carts/${cartId}/`)).json();
        cart.set(fetchedCart); // <-- this triggers reactivity

        console.log("CART:",$cart, "amount", $cart.total_amount);
        await createSharedViewForUser($shoppingListId);
        const all_shopping_lists = await (await fetch (`${baseURL}/shared-cart/${cartId}/shopping-lists`)).json();
        other_shopping_lists = all_shopping_lists.filter(shopping_list => shopping_list.id != $shoppingListId);
        console.log(other_shopping_lists, $shoppingListId);


        other_shopping_lists.forEach(shopping_list => {
          createSharedViewForUser(shopping_list.id)
        });
        console.log("Participants:", participants);
        
        try {
        // 1. Fetch original shared items
        const res = await fetch(`${baseURL}/shared-carts/${cartId}/shared-items/`);
        if (!res.ok) throw new Error("Failed to fetch initial shared cart items");
        const items = await res.json();

        console.log("🧺 Original SharedCartItems (before confirmation):");
        items.forEach(item => {
          const p = item.product;
          console.log(`${p.base_name} (${p.unit_quantity}${p.unit_label}) × ${item.quantity} @ £${item.unit_price}`);
        });

        // 2. 🔁 Simulate rebuild
        const rebuildRes = await fetch(`${baseURL}/shared-carts/${cartId}/simulate-rebuild/`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            base_names: $acceptedSavings.map(s => s.base_name)
          })
        });

        if (!rebuildRes.ok) throw new Error("Failed to simulate rebuild");
        const sim = await rebuildRes.json();

        console.log("SharedCartItems that WOULD BE DELETED:");
        sim.to_be_deleted.forEach(item => {
          const p = item.product;
          console.log(`${p.base_name} (${p.unit_quantity}${p.unit_label}) × ${item.quantity}`);
        });

        console.log("SharedCartItems that WOULD REMAIN:");
        sim.remaining.forEach(item => {
          const p = item.product;
          console.log(`${p.base_name} (${p.unit_quantity}${p.unit_label}) × ${item.quantity}`);
        });

      } catch (err) {
        console.error("Error during shared items loading or simulation:", err);
      }
    });
    async function getItemsInShoppingList(shoppingListId) {
      const response = await fetch(`${baseURL}/shopping-lists/${shoppingListId}/items`)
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
            console.error(`Failed to rebuild for ${base_name}:`, await response.text());
          } else {
            console.log(`Rebuilt shared items for: ${base_name}`);
          }
        } catch (err) {
          console.error(`Error rebuilding ${base_name}:`, err);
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
        const response = await fetch(`${baseURL}/shopping-lists/${$shoppingListId}/`, {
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

        console.log('Shopping List Updated:', data);

        confirmed = true;

        currentStep = 4;

        return data;
    }
    async function simulateRebuild() {
      const response = await fetch(`${baseURL}/shared-carts/${cartId}/simulate-rebuild/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ base_names: acceptedSavings.map(s => s.base_name) })
      });

      if (!response.ok) {
        console.error('❌ Failed to simulate rebuild');
        return;
      }

      const data = await response.json();
      toBeDeleted = data.to_be_deleted;
      remainingSharedItems = data.remaining;

      console.log("🧹 Would be deleted:", toBeDeleted);
      console.log("🧺 Would remain:", remainingSharedItems);
      console.log("✅ AcceptedSavings:", acceptedSavings);
    }
    async function createSharedViewForUser(shoppingListId){
      const shopping_list = await(await fetch(`${baseURL}/shopping-lists/${shoppingListId}`)).json();
      const user_name = shopping_list.user;
      user_shopping_list = await getItemsInShoppingList(shoppingListId);
      console.log(`Original user_shopping_list ${user_name}:`, user_shopping_list);
     
      const filteredShoppingList = user_shopping_list.filter(item =>
        !$acceptedSavings.some(suggestion =>
            suggestion.other_shopping_list_items.some(shoppingListItemId=>
                shoppingListItemId=== item.id
            )
        )
      );
     
      console.log("Filtered Shopping List:", filteredShoppingList);
      const filteredShoppingListWithSharedItems = [
      ...filteredShoppingList,
      ...$acceptedSavings
      .filter(suggestion => suggestion.sharer_shopping_list_id.includes(shoppingListId) || shoppingListId == suggestion.user_shopping_list_id)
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
      console.log("New shopping list:",filteredShoppingListWithSharedItems)


      // Calculate total for the participant
      const participantTotal = filteredShoppingListWithSharedItems.reduce((sum, item) => {
        return sum + (parseFloat(item.unit_price) * item.quantity);
      }, 0);
      participants.push({
        name: user_name,
        id: shoppingListId,
        items: filteredShoppingListWithSharedItems,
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
      console.log(data);
      if (res.status == 201){
        cart.set(data.cart)
      }
      console.log("New cart:", $cart.pickup_volunteers)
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
    $: thresholdMet = $cart ? $cart.total_amount >= free_delivery_threshold : false;


    function goBack() {
      window.history.back();
    }
    function openGuide() {
      goto("/sharing-guide")
    }
  </script>
 
  <div class="min-h-screen bg-gray-50 pb-24">
    <!-- ================= HEADER (Sticky) + PROGRESS BAR ================= -->
    <div class="bg-white shadow-sm sticky top-0 z-10">
      <!-- top row: back arrow + title -->
      <div class="px-4 py-3 flex items-center">
        <button on:click={goBack} class="p-2">
          <svg class="w-6 h-6 text-gray-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
        </button>
        <h1 class="flex-1 text-center text-lg font-semibold text-gray-900">
          View Overall Shopping Cart
        </h1>
        <div class="w-6"></div>
      </div>
    
      <!-- second row: progress bar + dots -->
      <div class="px-4 pb-3">
        <!-- 1) Bar container: no overflow-hidden, so circles aren’t clipped -->
        <div class="relative w-full h-3 bg-gray-200 rounded-full">
          <!-- 2) Green fill: width = ((currentStep-1)/(totalSteps-1))*100% -->
          <div
            class="absolute top-0 left-0 h-full bg-green-300 rounded-full transition-all duration-300"
            style="width: {
              currentStep === totalSteps 
                ? 100                        /* 100% when on the last step */
                : ((currentStep - 0.5) / totalSteps) * 100
            }%;"
          ></div>
    
          <!-- 3) Four step-circles, correctly positioned via style="left: …%" -->
          {#each Array(totalSteps) as _, idx}
            <div
              class="absolute top-1/2 transform -translate-x-1/2 -translate-y-1/2 flex items-center justify-center"
              style="left: {((idx + 0.5) / totalSteps) * 100}%;"
            >
              <!-- Outer white ring with gray border -->
              <div class="w-5 h-5 rounded-full bg-white border-2 border-gray-300 flex items-center justify-center">
                <!-- Inner dot: green if idx < currentStep, otherwise gray -->
                <div
                  class="w-2 h-2 rounded-full {idx + 1 <= currentStep ? 'bg-green-500' : 'bg-gray-300'}"
                ></div>
              </div>
            </div>
          {/each}
        </div>
    
        <!-- 4) Labels: use a 4-column grid so each text sits right under its circle -->
        <div class="grid grid-cols-4 mt-1 text-xs text-gray-800 font-semi">
          <div class="text-center font-bold">Your Shopping</div>
          <div class="text-center font-bold">Choose Cart</div>
          <div class="text-center font-bold">Savings</div>
          <div class="text-center font-bold">Confirm</div>
        </div>
      </div>
    </div>
<!-- ========== end header + progress bar ========== -->

    
 
    <!-- Cart Summary -->
    <div class="bg-white rounded-xl shadow p-4 mx-4 mt-4">
      <h2 class="font-semibold text-gray-800 mb-2">{cart.name}</h2>
 
      <p class="text-sm">
        <span class="{ thresholdMet ? 'text-green-600' : 'text-red-600' } font-medium">
          £{free_delivery_threshold} for free delivery
        </span>
        <span class="text-gray-600"> – {thresholdMet ? 'target met' : '£' + (free_delivery_threshold - $cart.total_amount).toFixed(2) + ' to go'}</span>
      </p>
 
      <div class="flex items-center space-x-2 mt-2 justify-between">
        <div>
           <span class="text-sm text-gray-600">Pickup:</span>
          <button class="px-3 py-1 bg-pink-50 text-pink-600 rounded-lg font-medium" on:click={handleVolunteer}> Volunteer</button>
        </div>
        <div class="flex items-center">
            <span  class="text-sm text-gray-600"> Current Volunteers: </span> 
            <AvatarRow users={$cart.pickup_volunteers}/>
        </div>
      
      </div>
 
      <p class="text-sm text-gray-500 mt-2">
        Order date: {formatDate($cart.order_at)}
      </p>
      <p class="text-sm text-gray-700 font-medium mt-1">
        Shopping Cart total: £{($cart.total_amount || 0).toFixed(2)}
      </p>

    </div>
    <!-- My Shopping List (always shown) -->
    {#if myShoppingList}
    <div class="bg-white rounded-xl shadow p-4 mx-4 mt-6">
      <h2 class="font-semibold text-gray-800 mb-2">{myShoppingList.name}</h2>

      {#if myShoppingList.items.length > 0}
        <ul class="space-y-1">
          {#each myShoppingList.items as item}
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
        <span>£{myShoppingList.total.toFixed(2)}</span>
      </div>
    </div>
    {/if}

 
    <!-- Each Participant’s personal shopping list -->
    <div class="bg-white p-4 mx-4 mt-6 rounded-xl shadow ">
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
            <div class="rounded-xl shadow p-4 bg-gray-50">
              <h3 class="font-medium text-gray-800 mb-2">{p.name}</h3>

              {#if p.items.filter(item => !item.is_shared).length > 0}
                <ul class="space-y-1">
                  {#each p.items.filter(item => !item.is_shared) as item}
                    <li class="flex justify-between text-gray-700">
                      <span>
                        {item.quantity} x {item.product.base_name} ({item.product.unit_quantity}{item.product.unit_label})
                      </span>
                    </li>
                  {/each}
                </ul>
              {:else}
                <p class="text-sm text-gray-500">No personal items</p>
              {/if}
            </div>
          {/each}

          {#if otherParticipants.length === 0}
            <p class="text-sm text-gray-500">No other participants</p>
          {/if}

          {#if sharedItemsCombined.length > 0}
            <div class="rounded-xl shadow p-4 bg-gray-50">
              <h3 class="font-medium text-gray-800 mb-2 ">Shared Items</h3>

              <ul class="space-y-1">
                {#each sharedItemsCombined as item}
                  <li class="flex justify-between text-gray-700">
                    <span>
                      {item.quantity} x {item.product.base_name} ({item.product.unit_quantity}{item.product.unit_label})
                    </span>
                  </li>
                {/each}
              </ul>
            </div>
          {/if}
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
      {#if confirmed}
        <button
          on:click={() => goto('/carts')}
          class="flex-1 py-3 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg transition"
        >
          Back to Carts
        </button>
      {/if}
    </div>
  </div>
  </div>
 

