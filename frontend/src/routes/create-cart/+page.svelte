<script lang="ts">
  import { onMount } from "svelte";
  import { goto } from "$app/navigation";
  import { baseURL } from "$lib/constants";
  import { userId, basketId } from "$lib/stores.js";

  let deliveryDate: string = "";
  let minFreeDelivery: number = 40.0;
  let hasFreeDelivery: boolean = true;
  let loading = false;
  let error = "";
  let basketItems = [];

  const today = new Date().toISOString().split("T")[0];
  const maxDateObj = new Date();
  maxDateObj.setDate(maxDateObj.getDate() + 14);
  const maxDate = maxDateObj.toISOString().split("T")[0];

  // Fetch current user's individual basket items
  onMount(async () => {
    try {
      const response = await fetch(`${baseURL}/baskets/${$basketId}`);
      if (!response.ok) throw new Error("Failed to load basket");
      basketItems = await response.json();
      console.log("Fetched basketItems:", basketItems);
    } catch (e) {
      error = (e as Error).message;
    }
  });

  async function createSharedCart() {
    loading = true;
    error = "";
    try {
      const payload = {
        order_date: deliveryDate,
        free_delivery_threshold: hasFreeDelivery ? minFreeDelivery : null,
        has_free_delivery: hasFreeDelivery,
        items: basketItems.map((item) => ({
          product: item.product_id,
          quantity: item.quantity,
          unit_price: item.unit_price,
        })),
      };
      const response = await fetch(`${baseURL}/shared-carts/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!response.ok) throw new Error("Failed to create shared cart");
      const data = await response.json();
      goto(`/sharing-cart/${data.id}`);
    } catch (e) {
      error = (e as Error).message;
    } finally {
      loading = false;
    }
  }
</script>

<div class="max-w-xl mx-auto bg-white rounded-xl shadow p-6 mt-8">
  <h1 class="text-xl font-semibold mb-4">Create a Shared Cart</h1>

  {#if error}
    <div class="text-red-600 mb-2">{error}</div>
  {/if}

  <!-- Pick delivery date (user can't pick a date earlier than today) -->
  <form on:submit|preventDefault={createSharedCart} class="space-y-4">
    <div>
      <label class="block font-medium mb-1">Preferred Delivery Date</label>
      <input
        type="date"
        bind:value={deliveryDate}
        required
        min={today}
        max={maxDate}
        class="border rounded px-3 py-2 w-full"
      />
    </div>

    <div>
      <label class="block font-medium mb-1"
        >Minimum Price for Free Delivery</label
      >
      <div class="flex items-center space-x-2">
        <span class="border rounded px-3 py-2 w-32 bg-gray-100"
          >{minFreeDelivery.toFixed(2)}</span
        >
        <label class="flex items-center space-x-1">
          <input type="checkbox" bind:checked={hasFreeDelivery} />
          <span>Supermarket offers free delivery</span>
        </label>
      </div>
      {#if !hasFreeDelivery}
        <div class="text-gray-500 text-sm mt-1">
          No free delivery for this cart
        </div>
      {/if}
    </div>

    <div>
      <label class="block font-medium mb-1">Items to Add</label>
      <ul class="list-disc ml-6 text-gray-700">
        {#each basketItems as item}
          <li>{item.title} - {item.quantity} {item.unit_label}</li>
        {/each}
      </ul>
      {#if basketItems.length === 0}
        <div class="text-gray-500 text-sm">Your basket is empty.</div>
      {/if}
    </div>

    <button
      type="submit"
      class="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-3 rounded-lg mt-4"
      disabled={loading || basketItems.length === 0}
    >
      {loading ? "Creating..." : "Create Shared Cart"}
    </button>
  </form>
</div>
