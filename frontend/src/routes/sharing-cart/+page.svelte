<script>
    import { goto } from "$app/navigation";

    // Mocked cart data
    let cart = {
      id: 1,
      name: "Shopping Cart 1",
      freeDeliveryThreshold: 40.00,
      currentTotal: 48.73,
      pickupVolunteer: "Volunteer",
      orderDate: "2025-05-20",
      participants: [
        {
          name: "Me",
          items: [
            { id: 1, title: "Eggs", qty: 1, unitLabel: "6-pack", price: 1.45, shared: false },
            { id: 2, title: "Mince pork", qty: 500, unitLabel: "g", price: 2.25, shared: true },
            { id: 3, title: "Iceberg lettuce", qty: 1, unitLabel: "pc", price: 1.00, shared: false },
          ]
        },
        {
          name: "Alice",
          items: [
            { id: 4, title: "Milk", qty: 2, unitLabel: "L", price: 2.00, shared: false },
            { id: 2, title: "Mince pork", qty: 500, unitLabel: "g", price: 2.25, shared: true },
          ]
        }
      ]
    };
  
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
  
    // compute each participant's personal total
    $: participantTotals = cart.participants.map(p => ({
      name: p.name,
      total: p.items
        .filter(i => !i.shared)
        .reduce((sum, i) => sum + i.price, 0),
      personalItems: p.items.filter(i => !i.shared)
    }));
  
    // gather all shared items (could dedupe by id if needed)
    $: sharedItems = cart.participants
      .flatMap(p => p.items.filter(i => i.shared));
  
    // compute shared total
    $: sharedTotal = sharedItems.reduce((sum, i) => sum + i.price, 0);
  
  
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
      {#each participantTotals as p}
        <div class="bg-white rounded-xl shadow p-4">
          <h3 class="font-medium text-gray-800 mb-2">{p.name}</h3>
  
          {#if p.personalItems.length > 0}
            <ul class="space-y-1">
              {#each p.personalItems as item}
                <li class="flex justify-between text-gray-700">
                  <span>{item.title} – {item.qty} {item.unitLabel}</span>
                  <span>£{item.price.toFixed(2)}</span>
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
  
    <!-- Shared Items -->
    {#if sharedItems.length}
      <div class="bg-white rounded-xl shadow p-4 mx-4 mt-6">
        <h3 class="font-medium text-gray-800 mb-2">Shared Items</h3>
  
        <ul class="space-y-1">
          {#each sharedItems as item}
            <li class="flex justify-between text-gray-700">
              <span>{item.title} – {item.qty} {item.unitLabel}</span>
              <span>£{item.price.toFixed(2)}</span>
            </li>
          {/each}
        </ul>
  
        <div class="border-t border-gray-200 pt-2 mt-2 flex justify-between font-semibold">
          <span>Shared total:</span>
          <span>£{sharedTotal.toFixed(2)}</span>
        </div>
      </div>
    {/if}
  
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
  