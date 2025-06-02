<script>
    import { goto } from "$app/navigation";
    import { page } from '$app/state';

    const baseURL = "https://drp54-f80fd876ffe7.herokuapp.com";

    $: cartId = page.url.searchParams.get('cartId');

    // Mocked shared-purchase groups
    let shareGroups = [
      {
        id: 'eggs',
        title: 'Eggs',
        unitLabel: 'eggs',
        participants: [
          { name: 'Me', qty: 6, price: 1.25 },
          { name: 'Anson', qty: 6, price: 1.25 },
          { name: 'Emma', qty: 12, price: 2.12 },
        ],
        bulk: { totalQty: 24, price: 4.00 }
      },
      {
        id: 'pork',
        title: 'Mince Pork',
        unitLabel: 'g',
        participants: [
          { name: 'Me', qty: 500, price: 3.25 },
          { name: 'Fred', qty: 500, price: 3.25 },
        ],
        bulk: { totalQty: 1000, price: 5.00 }
      }
    ];
  
    // Compute per-group and total savings
    shareGroups = shareGroups.map(group => {
      const me = group.participants.find(p => p.name === 'Me');
      const origCost = me.price;
      const unitCostShared = group.bulk.price / group.bulk.totalQty;
      const sharedCost = unitCostShared * me.qty;
      return {
        ...group,
        me: { ...me, origCost, sharedCost, saved: origCost - sharedCost }
      };
    });
  
    $: totalSavings = shareGroups.reduce((sum, g) => sum + g.me.saved, 0);
  
    function goBack() {
      // wire up your router or history.back()
      window.history.back();
    }
  
    async function confirmAdd() {
      if (!cartId) {
        alert("No cart selected.");
        return;
      }
      try {
        const response = await fetch(`${baseURL}/sharedcarts/${cartId}/`, {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({ is_added: true })
        });
        if (!response.ok) throw new Error('Failed to confirm joining cart');
        // Optionally: show success, then navigate
        goto("/sharing-cart");
      } catch (error) {
        alert("Failed to confirm joining cart.");
        console.error(error);
      }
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
          View Potential Savings
        </h1>
        <div class="w-10"></div>
      </div>
    </div>
  
    <!-- Content -->
    <div class="px-4 pt-6 space-y-6">
      <h2 class="text-base font-semibold text-gray-800">Savings Through Shared Purchase</h2>
  
      {#each shareGroups as group}
        <div class="bg-white rounded-xl shadow p-4">
          <!-- Participants List -->
          {#each group.participants as p}
            <div class="flex justify-between mb-1">
              <span class="text-gray-700">{p.name} : {p.qty} {group.unitLabel}</span>
              <span class="font-medium text-gray-900">£{p.price.toFixed(2)}</span>
            </div>
          {/each}
  
          <!-- Bulk offer -->
          <div class="flex items-center justify-between border-t border-dotted border-gray-300 pt-2 mt-2">
            <span class="italic text-gray-600">{group.bulk.totalQty} {group.unitLabel} pack</span>
            <span class="font-semibold text-gray-900">£{group.bulk.price.toFixed(2)}</span>
          </div>
  
          <!-- Your saving -->
          <div class="mt-2 text-right text-green-600 font-semibold">
            Save: £{group.me.origCost.toFixed(2)} → £{group.me.sharedCost.toFixed(2)} = £{group.me.saved.toFixed(2)}
          </div>
        </div>
      {/each}
  
      <!-- Total -->
      <div class="bg-white rounded-xl shadow p-4 flex justify-between items-center">
        <span class="text-lg font-medium text-gray-800">Total Savings</span>
        <span class="text-2xl font-bold text-green-600">£{totalSavings.toFixed(2)}</span>
      </div>
    </div>
  
    <!-- Footer Buttons -->
    <div class="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 px-4 py-4 flex space-x-4">
      <button
        on:click={goBack}
        class="flex-1 py-3 bg-white text-green-600 border-2 border-green-600 rounded-lg font-medium hover:bg-green-50 transition"
      >
        Back
      </button>
      <button
        on:click={confirmAdd}
        class="flex-1 py-3 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 transition"
      >
        Confirm add to Cart
      </button>
    </div>
  </div>
  