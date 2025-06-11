
<script lang="ts">
    // Helper to compute GCD and simplify a fraction
    function gcd(a: number, b: number): number {
      return b === 0 ? a : gcd(b, a % b);
    }
  
    function simplifyFraction(n: number, d: number): string {
      const g = gcd(n, d);
      return `${n / g}/${d / g}`;
    }
  
    // Mocked shared-purchase data
    let sharedProducts = [
      {
        id: 'pork',
        title: 'Mince Pork',
        totalQty: 2000,
        unitLabel: 'g',
        shares: [
          { name: 'Me', qty: 500 },
          { name: 'Emma', qty: 500 },
          { name: 'Anson', qty: 1000 },
        ]
      },
      {
        id: 'eggs',
        title: 'Eggs',
        totalQty: 24,
        unitLabel: 'pcs',
        shares: [
          { name: 'Me', qty: 6 },
          { name: 'Emma', qty: 6 },
          { name: 'Fred', qty: 12 },
        ]
      }
    ].map(prod => ({
      ...prod,
      shares: prod.shares.map(s => ({
        ...s,
        fraction: simplifyFraction(s.qty, prod.totalQty)
      }))
    }));
  
    function goBack() {
      window.history.back();
    }
  </script>
  
  <div class="min-h-screen bg-gray-50 pb-20">
    <!-- Sticky Header -->
    <div class="bg-white shadow-sm sticky top-0 z-10">
      <div class="px-4 py-4 flex items-center">
        <button on:click={goBack} class="p-2">
          <svg class="w-6 h-6 text-gray-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
          </svg>
        </button>
        <h1 class="flex-1 text-center text-lg font-semibold text-gray-900">
          Sharing Guide
        </h1>
        <div class="w-6"></div>
      </div>
    </div>
  
    <!-- Content -->
    <div class="px-4 pt-6 space-y-6">
      {#each sharedProducts as prod, i}
        <!-- Product Header -->
        <div>
          <h2 class="text-base font-medium text-gray-800">
            Product: {prod.title} — {prod.totalQty}{prod.unitLabel}
          </h2>
        </div>
  
        <!-- Shares List -->
        <ul class="space-y-1">
          {#each prod.shares as s}
            <li class="flex justify-between text-gray-700">
              <span>{s.name} — {s.qty}{prod.unitLabel}</span>
              <span>({s.fraction})</span>
            </li>
          {/each}
        </ul>
  
        {#if i < sharedProducts.length - 1}
          <!-- dotted divider -->
          <div class="border-t border-gray-300 border-dotted my-4"></div>
        {/if}
      {/each}
    </div>
  </div>
  