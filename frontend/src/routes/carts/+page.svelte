<script lang="ts">
  import { goto } from "$app/navigation";
  import { onMount } from "svelte"; // onDestroy removed as no timeouts are used
  import { userId, basketId, cart } from "$lib/stores.js";
  import AvatarRow  from "$lib/components/AvatarRow.svelte";
  import { baseURL } from "$lib/constants";

  let shoppingCarts = [];

  onMount(async () => {
    // Fetch initial basket ID (if needed for other parts of your app)
    try {
      const basketResponse = await fetch(`${baseURL}/baskets/`);
      if (basketResponse.ok) {
        const basketData = await basketResponse.json();
        // Added optional chaining for basketData[0].id for safety
        if (basketData && basketData.length > 0 && basketData[0]?.id) {
          basketId.set(basketData[0].id);
          console.log("Basket ID set:", $basketId);
        } else {
          console.warn("No valid basket ID found or baskets array is empty.");
        }
      } else {
        console.error("Failed to fetch baskets:", basketResponse.status);
      }
    } catch (error) {
        console.error("Error fetching initial basket ID:", error);
    }

    // Fetch shared carts
    try {
      const response = await fetch(`${baseURL}/shared-carts/`);
      if (!response.ok) throw new Error(`Failed to fetch carts: ${response.status}`);
      const data = await response.json();
      data.sort((a, b) => {
        return new Date(a.delivery_at).getTime() - new Date(b.delivery_at).getTime();
      });
      shoppingCarts = data;
    } catch (error) {
      console.error("Error fetching shared-carts:", error);
    }
  });

  // Determines if the animation class should be applied
  function getCartTextAnimationClass(cartOrderAt: string): string {
    if (isDeadlineToday(cartOrderAt)) {
      return 'animate-pop-and-glow'; // Single class for infinite animation
    }
    return ''; // No animation
  }

  function isDeadlineToday(orderAtIso: string): boolean {
    const now = new Date();
    const orderDate = new Date(orderAtIso);

    const isSameDay =
      now.getFullYear() === orderDate.getFullYear() &&
      now.getMonth() === orderDate.getMonth() &&
      now.getDate() === orderDate.getDate();

    return isSameDay && now < orderDate;
  }

  function colorFor(name: string) {
    let hash = 0;
    for (let i = 0; i < name.length; i++) {
      hash = name.charCodeAt(i) + (hash << 5) - hash;
    }
    const hue = Math.abs(hash) % 360;
    return `hsl(${hue}, 80%, 80%)`;
  }

  function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  }

  function formatDateWithoutYear(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
    });
  }

  async function handleAddToCart(cartId) {
    goto(`/savings/${cartId}`);
  }

  function handleCreateNewCart() {
    console.log("Creating new cart");
    goto("/create-cart");
  }

</script>

<div class="min-h-screen bg-gray-50 pb-20">
  <div class="bg-white shadow-sm sticky top-0 z-10">
    <div class="px-4 py-4">
      <div class="flex items-center justify-between">
        <button class="p-2 -ml-2" aria-label="Go Back">
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
        </button>
        <h1 class="text-lg font-semibold text-gray-900">Flat Shopping Carts</h1>
        <div class="w-6 h-6 p-2 mr-2"></div> </div>
    </div>
  </div>

  <div class="px-4 py-4">
    <p class="text-sm text-gray-600 text-center">
      Join existing shopping carts to save on delivery
    </p>
  </div>

  <div class="px-4 space-y-4">
    {#each shoppingCarts as cart (cart.id)}
      <div
        class="
          relative
          rounded-2xl transition-all
          duration-200
          hover:shadow-md
          "
      >
        <div class="relative bg-white rounded-2xl shadow-sm p-4 transition-all duration-200 hover:shadow-md">
          <div class="absolute top-5 right-3 flex -space-x-2">
            <div class="absolute top-3 right-3 flex -space-x-2">
              {#each cart.users.slice(0, 2) as u}
                <div
                  class="w-8 h-8 rounded-full border-2 border-white
                        flex items-center justify-center
                        text-sm font-medium text-gray-800"
                  title={u.username}
                  style="background-color: {colorFor(u.username)}"
                >
                  {u.username.charAt(0).toUpperCase()}
                </div>
              {/each}
              {#if cart.users.length > 2}
                <div
                  class="w-8 h-8 rounded-full border-2 border-white
                        flex items-center justify-center
                        text-sm font-medium text-gray-800 bg-gray-400"
                  title="+{cart.users.length - 2} more"
                >
                  +{cart.users.length - 2}
                </div>
              {/if}
            </div>
          </div>

          <div class="flex items-center justify-between mb-3">
            <div class="flex items-center space-x-3">
              <div class="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6.28"
                  />
                </svg>
              </div>
              <div>
                <p class="text-sm text-gray-500">Delivered by</p>
                <h3 class="text-m font-bold text-gray-900">
                  {formatDate(cart.delivery_at)},{" "}
                  {new Date(cart.delivery_at).toLocaleTimeString("en-US", {
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </h3>
              </div>
            </div>
          </div>

          <div class="grid grid-cols-4 gap-4 mb-4">
            <div class="text-center">
              <p class="text-xs text-gray-500 mb-1">Current Total</p>
              <p class="text-l font-medium text-gray-900">${cart.total_amount.toFixed(2)}</p>
            </div>

            <div class="text-center">
              <p class="text-xs text-gray-500 mb-1">Free Delivery</p>
              <div class="flex items-center justify-center">
                {#if cart.has_free_delivery}
                  <div class="flex items-center space-x-1 text-green-600">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                    </svg>
                    <span class="text-sm font-medium">Yes</span>
                  </div>
                {:else}
                  <div class="flex items-center space-x-1 text-red-500">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                    </svg>
                    <span class="text-sm font-medium">No</span>
                  </div>
                {/if}
              </div>
            </div>

            <div class="text-center">
              <p class="text-xs text-gray-500 mb-1">Potential Savings</p>
              <p class="text-l font-medium text-green-600">${cart.potential_savings.toFixed(2)}</p>
            </div>

            <div class="text-center">
              <p class="text-xs text-gray-500 mb-1">Order by</p>
              <p class="text-sm font-medium text-gray-900">
                <span class="{getCartTextAnimationClass(cart.order_at)}">
                  {formatDateWithoutYear(cart.order_at)},{" "}
                  {new Date(cart.order_at).toLocaleTimeString("en-US", {
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </span>
              </p>
            </div>
          </div>

          {#if cart.is_added} <button
              class="w-full bg-pink-600 hover:bg-pink-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200 shadow-sm"
              on:click={() => alert("Already added! (Temporary message)")}
              aria-label="Cart already added"
            >
              Already Added
            </button>
          {:else}
            <button
              class="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200 shadow-sm"
              on:click={() => handleAddToCart(cart.id)}
              aria-label="Add to this cart"
            >
              Add to This Cart
            </button>
          {/if}
        </div>
      </div>
    {/each}

    {#if shoppingCarts.length === 0}
      <div class="text-center py-12">
        <div
          class="w-24 h-24 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center"
        >
          <svg
            class="w-12 h-12 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6.28"
            />
          </svg>
        </div>
        <h3 class="text-lg font-medium text-gray-900 mb-2">
          No shopping carts available
        </h3>
        <p class="text-gray-500 mb-4">
          Be the first to create a shopping cart for your flat
        </p>
        <button
          class="bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-6 rounded-lg transition-colors duration-200"
          on:click={handleCreateNewCart}
        >
          Create New Cart
        </button>
      </div>
    {/if}
  </div>

  <div class="fixed bottom-6 right-6 z-50">
    <button
      class="w-14 h-14 bg-green-600 hover:bg-green-700 text-white rounded-full shadow-lg hover:shadow-xl transition-all duration-200 flex items-center justify-center"
      on:click={handleCreateNewCart}
      aria-label="Create new cart" 
    >
      <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
      </svg>
    </button>
  </div>
</div>

<style>
  /* Keyframes for the pop and glow effect */
  @keyframes popAndGlowAnimation {
    0%, 100% {
      transform: scale(1);
      text-shadow: none; /* Or a very subtle persistent base glow if you like */
      /* color: inherit; /* Text color returns to normal or its base if it changed during pulse */
    }
    50% {
      transform: scale(1.08); /* Pop effect */
      /* Red glow */
      text-shadow: 0 0 7px rgba(239, 68, 68, 0.8), 0 0 14px rgba(239, 68, 68, 0.5);
      /* Optionally, make the text color red during the brightest part of the pulse */
      /* color: #ef4444; */
    }
  }

  /* Class for the infinite pop and glow animation */
  .animate-pop-and-glow {
    display: inline-block; /* For better transform behavior */
    animation: popAndGlowAnimation 1.5s infinite ease-in-out; /* Infinite loop, 1.5s duration */
    /* The text color will be inherited (text-gray-900) unless changed in keyframes */
  }
</style>