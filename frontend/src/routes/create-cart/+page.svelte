<script lang="ts">
  import { onMount } from "svelte";
  import { goto } from "$app/navigation";
  import { baseURL } from "$lib/constants";
  import { shoppingListId } from "$lib/stores.js";

  /* ────────── state ────────── */
  let deliveryDate = "";      // "YYYY-MM-DD"
  let deliveryTime = "12:00"; // "HH:MM" – default noon
  let minFreeDelivery = 40.0;
  let loading = false;
  let error = "";
  let shopping_list: any[] = [];

  /* ────────── derived values (reactive) ────────── */
  let orderCutoffDisplay = "";
  $: {
    if (deliveryDate) {
      const d = new Date(`${deliveryDate}T${deliveryTime || "12:00"}`);
      d.setDate(d.getDate() - 1);            // minus one day
      d.setHours(12, 0, 0, 0);               // 12 : 00
      orderCutoffDisplay = d.toLocaleString();
    } else {
      orderCutoffDisplay = "";
    }
  }

  /* ────────── initial load – user’s shopping list ────────── */
  onMount(async () => {
    try {
      const r = await fetch(`${baseURL}/shopping-lists/${$shoppingListId}/items`);
      if (!r.ok) throw new Error("Failed to load shopping list");
      shopping_list = await r.json();
    } catch (e) {
      error = (e as Error).message;
    }
  });

  /* ────────── submit ────────── */
  async function createSharedCart() {
    if (loading || shopping_list.length === 0) return;
    loading = true; 
    error = "";

    /* Build delivery_at = user date + chosen/ default time */
    const deliveryAtISO = new Date(`${deliveryDate}T${deliveryTime || "12:00"}`)
                            .toISOString();   // send ISO-8601

    try {
      const r = await fetch(`${baseURL}/shared-carts/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          delivery_at:             deliveryAtISO,   // ← only required field
          free_delivery_threshold: minFreeDelivery
        }),
      });

      if (!r.ok) {
        console.error(await r.clone().json());    // helpful while developing
        throw new Error("Failed to create shared cart");
      }

      const sharedCart = await r.json();
      console.log("Created shared cart:", sharedCart);
      const cartId = sharedCart.id
      goto(`/sharing-cart/${cartId}`);     // or your target route
    } catch (e) {
      error = (e as Error).message;
    } finally {
      loading = false;
    }
  }

  /* ────────── helpers ────────── */
  const today     = new Date().toISOString().split("T")[0];
  const maxDate   = (() => { const d = new Date(); d.setDate(d.getDate() + 14);
                             return d.toISOString().split("T")[0]; })();
</script>

<!-- ────────── markup ────────── -->
<div class="max-w-xl mx-auto bg-white rounded-xl shadow p-6 mt-8">
  <h1 class="text-xl font-semibold mb-4">Create a Shared Cart</h1>

  {#if error}
    <div class="text-red-600 mb-3">{error}</div>
  {/if}

  <form on:submit|preventDefault={createSharedCart} class="space-y-5">
    <!-- Delivery date -->
    <div>
      <label class="block font-medium mb-1">Delivery date</label>
      <input type="date"
             bind:value={deliveryDate}
             required
             min={today}
             max={maxDate}
             class="border rounded px-3 py-2 w-full"/>
    </div>

    <!-- Optional: delivery time (defaults to 12:00) -->
    <div>
      <label class="block font-medium mb-1">Delivery time</label>
      <input type="time"
             bind:value={deliveryTime}
             step="900"          
             class="border rounded px-3 py-2 w-full"/>
    </div>

    <!-- Derived cut-off (read-only) -->
    {#if orderCutoffDisplay}
      <div class="bg-gray-50 border rounded px-4 py-3">
        <p class="text-sm text-gray-600">
          <strong>Order must be placed by:</strong><br/>
          {orderCutoffDisplay}
        </p>
      </div>
    {/if}

    <button type="submit"
            class="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-3 rounded-lg"
            disabled={loading || shopping_list.length === 0 || !deliveryDate}>
      {loading ? "Creating…" : "Confirm & Create"}
    </button>
  </form>
</div>
