<script lang="ts">
  import { formatUnit } from '$lib/utils.js';

  /* props coming from the parent page */
  export let product: any;
  export let qty: number             = 0;
  export let participants: any[]     = [];   // [{name:'A', qty:3}, …]
  export let isShared: boolean       = false;

  /* callback functions – parent supplies them */
  export let onPlus        = () => {};
  export let onMinus       = () => {};
  export let onToggleShare = () => {};
</script>

<div class="group relative bg-white border border-gray-200 rounded-[var(--radius-card)]
            overflow-hidden shadow-sm hover:shadow-xl transition-all duration-300
            ring-4 ring-offset-2 ring-transparent
            {isShared ? 'ring-violet-500' : product.offer ? 'ring-emerald-400' : ''}">

  <!-- Image -->
  <img src={product.image_url || '/placeholder.svg'}
       alt={product.base_name}
       class="w-full h-40 object-contain bg-gray-50 group-hover:scale-105 transition-transform duration-300" />

  <!-- Category badge -->
  <span class="absolute top-3 left-3 text-xs font-medium px-2 py-0.5 rounded-full
               bg-white/80 backdrop-blur border border-gray-200 shadow">
    {product.category}
  </span>

  <!-- Offer / group-buy badge -->
  {#if isShared}
    <span class="badge-purple absolute top-3 right-3">GROUP BUY</span>
  {:else if product.offer}
    <span class="badge-green absolute top-3 right-3">OFFER {product.offer}</span>
  {/if}

  <!-- Body -->
  <div class="p-5 flex flex-col gap-4">
    <!-- Title & price -->
    <div class="flex justify-between gap-4">
      <div>
        <h3 class="font-semibold text-gray-900">{product.base_name}</h3>
        <p class="text-sm text-gray-500">
          {formatUnit(product.unit_quantity, product.unit_label)}
        </p>
      </div>
      <p class="text-xl font-bold text-gray-900">£{product.base_price}</p>
    </div>

    <!-- Quantity controls -->
    <div class="flex items-center justify-end gap-4">
      <button class="qty-btn {qty===0 && 'btn-disabled'}" on:click={onMinus} disabled={qty===0}>−</button>
      <span class="w-8 text-center font-semibold">{qty}</span>
      <button class="qty-btn" on:click={onPlus}>＋</button>
    </div>

    <!-- Participants -->
    {#if participants.length}
      <div class="flex items-center gap-2 text-xs text-gray-600 bg-gray-50 p-2 rounded-lg">
        <div class="flex -space-x-2">
          {#each participants.slice(0,4) as p}
            <div class="w-6 h-6 rounded-full bg-blue-100 flex items-center justify-center
                        text-[10px] font-bold border-2 border-white">
              {p.name[0].toUpperCase()}
            </div>
          {/each}
        </div>
        <span>{participants.reduce((t,p)=>t+p.quantity,0)} in group cart</span>
      </div>
    {/if}

    <!-- Share toggle -->
    {#if qty>0 && !product.offer}
      <label class="flex items-center gap-2 text-sm text-blue-700">
        <input type="checkbox" checked={isShared} on:change={onToggleShare}
               class="accent-blue-600 rounded" />
        Opt&nbsp;for&nbsp;group&nbsp;buy
      </label>
    {/if}
  </div>
</div>

<!-- <style>
  .qty-btn{ @apply w-8 h-8 rounded-full bg-blue-600 text-white grid place-items-center
                  hover:bg-blue-700 active:scale-95 transition disabled:opacity-40;}
  .btn-disabled{ @apply cursor-not-allowed bg-gray-300 text-gray-600;}
  .badge-green{ @apply text-xs font-bold px-2 py-0.5 rounded-full
                     bg-gradient-to-r from-emerald-500 to-teal-600 text-white;}
  .badge-purple{ @apply text-xs font-bold px-2 py-0.5 rounded-full
                      bg-gradient-to-r from-violet-500 to-purple-600 text-white;}
</style> -->
