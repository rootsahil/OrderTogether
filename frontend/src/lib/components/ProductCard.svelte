<script lang="ts">
  import { formatUnit } from '$lib/utils.js';
  import { baseURL } from '$lib/constants';

  // ─── Props ────────────────────────────────────────────────────────────────
  export let product: any;
  export let qty: number           = 0;
  export let participants: any[]   = [];   // [{ name, quantity } …]
  export let isShared: boolean     = false;

  // callbacks provided by parent component
  export let onPlus        = () => {};
  export let onMinus       = () => {};
  export let onToggleShare = () => {};

  // ─── Derived values ───────────────────────────────────────────────────────
  /** Ensure the product image is an **absolute** URL or fall-back to placeholder */
  $: imageSrc = product.image_url
        ? (product.image_url.startsWith('http')
              ? product.image_url
              : `${baseURL}${product.image_url}`)
        : '/placeholder.svg';

  /** Tailwind ring colour depending on state */
  $: ringClass = isShared
        ? 'ring-violet-500'
        : product.offer
            ? 'ring-emerald-400'
            : '';
</script>

<!-- ────────────────────────────────────────────────────────────────────────── -->
<div class="group relative bg-white border border-gray-200 rounded-[var(--radius-card)]
            overflow-hidden shadow-sm hover:shadow-xl transition-all duration-300
            ring-4 ring-offset-2 ring-transparent {ringClass}">

  <!-- Image -->
  <img src={imageSrc}
       alt={product.base_name}
       loading="lazy"
       class="w-full h-40 object-contain bg-gray-50 group-hover:scale-105 transition-transform duration-300" />

  <!-- Category badge -->
  <span class="absolute top-3 left-3 text-xs font-medium px-2 py-0.5 rounded-full
               bg-white/80 backdrop-blur border border-gray-200 shadow">
    {product.category}
  </span>

  <!-- Offer / group-buy badge -->
  {#if isShared}
    <span class="absolute top-3 right-3 text-xs font-bold px-2 py-0.5 rounded-full
                 bg-gradient-to-r from-violet-500 to-purple-600 text-white">
      GROUP BUY
    </span>
  {:else if product.offer}
    <span class="absolute top-3 right-3 text-xs font-bold px-2 py-0.5 rounded-full
                 bg-gradient-to-r from-emerald-500 to-teal-600 text-white">
      OFFER {product.offer}
    </span>
  {/if}

  <!-- Body -->
  <div class="p-5 flex flex-col gap-4">
    <!-- Title & price -->
    <div class="flex justify-between gap-4">
      <div>
        <h3 class="font-semibold text-gray-900">{product.base_name}</h3>
        <p class="text-sm text-gray-500">{formatUnit(product.unit_quantity, product.unit_label)}</p>
      </div>
      <p class="text-xl font-bold text-gray-900">£{product.base_price}</p>
    </div>

    <!-- Quantity controls -->
    <div class="flex items-center justify-end gap-4">
      <button class="w-8 h-8 rounded-full grid place-items-center transition
                     {qty === 0 ? 'cursor-not-allowed bg-gray-300 text-gray-600' : 'bg-blue-600 hover:bg-blue-700 text-white'}"
              on:click={onMinus}
              disabled={qty === 0}>−</button>

      <span class="w-8 text-center font-semibold">{qty}</span>

      <button class="w-8 h-8 rounded-full bg-blue-600 text-white grid place-items-center
                     hover:bg-blue-700 active:scale-95 transition"
              on:click={onPlus}>＋</button>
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
        <span>{participants.reduce((t, p) => t + p.quantity, 0)} in group cart</span>
      </div>
    {/if}

    <!-- Group-buy toggle -->
    {#if qty > 0 && !product.offer}
      <label class="flex items-center gap-2 text-sm text-blue-700">
        <input type="checkbox"
               class="accent-blue-600 rounded"
               checked={isShared}
               on:change={onToggleShare} />
        Opt&nbsp;for&nbsp;group&nbsp;buy
      </label>
    {/if}
  </div>
</div>

<style>
/* relies on global Tailwind imports (base / components / utilities) */
</style>