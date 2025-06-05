<script lang="ts">
  import { goto } from "$app/navigation";
  import { onMount } from "svelte";
  import { userId, basketId, cart } from "$lib/stores.js";
  import { baseURL } from "$lib/constants";

  let shoppingCarts = [];
  let showFilterDropdown = false;
    onMount(
      async () => {
        const superuser = await searchUsers("kelly");
        userId.set(superuser.id);
        console.log(`Setting userId to: ${superuser.id}`)
        const response = await fetch(`${baseURL}/baskets/`)
        const data = await response.json();
        basketId.set(data[0].id); // Set the first basket ID as default TODO: add user id
        console.log('Basket ID set:', $basketId);
        try {
          const response = await fetch(`${baseURL}/shared-carts/`);
          console.log(response)
          if (!response.ok) throw new Error('Failed to fetch carts');

          const data = await response.json();
          shoppingCarts = data;
          console.log("CARTS", shoppingCarts);
        } catch (error) {
          console.error('Error fetching carts:', error);
        }
    });
function handleFilter() {
    showFilterDropdown = !showFilterDropdown;
  }

   function handlePotentialSavings() {
    shoppingCarts = shoppingCarts.sort((a, b) => b.potential_savings - a.potential_savings);
    showFilterDropdown = false;
  }

  function handleDeliveryDate() {
    shoppingCarts = shoppingCarts.sort((a, b) => new Date(a.delivery_at) - new Date(b.delivery_at));
    showFilterDropdown = false;
  }

function colorFor(name: string) {
    let hash = 0;
    for (let i = 0; i < name.length; i++) {
      hash = name.charCodeAt(i) + ((hash << 5) - hash);
    }
    const hue = Math.abs(hash) % 360;
    // keep saturation/lightness fixed so all circles look similar in brightness
    return `hsl(${hue}, 80%, 80%)`;
  }
  async function searchUsers(name) {
    const res = await fetch(`${baseURL}/users/search/?name=${name}`)
    const data = await res.json()
    console.log("Users found:", data)
    return data[0]
  }
  async function updateCartField(cartId, fieldName, value) {
    try {
      const response = await fetch(`${baseURL}/shared-carts/${cartId}/`, {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ [fieldName]: value }),
      });

      if (!response.ok) {
        throw new Error("Failed to update cart");
      }

      const data = await response.json();
      console.log("Cart updated:", data);
      return data;
    } catch (error) {
      console.error("Error updating cart:", error);
    }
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

  // In your cart listing page, modify the handleAddToCart function:
  async function handleAddToCart(cartId) {
    // Pass the cart ID as a URL parameter
    goto(`/savings/${cartId}`);
  }

  function handleCreateNewCart() {
    console.log("Creating new cart");
    // Navigate to create cart page
    goto("/create-cart");
  }
</script>

<div class="min-h-screen bg-gray-50 pb-20">
  <!-- Header -->
 <div class="bg-white shadow-sm sticky top-0 z-10">
  <div class="px-4 py-4">
    <div class="flex items-center justify-between">
      <button class="p-2 -ml-2">
        <svg
          class="w-6 h-6"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M15 19l-7-7 7-7"
          />
        </svg>
      </button>
      <h1 class="text-lg font-semibold text-gray-900">Flat Shopping Carts</h1>
      <div class="flex items-center space-x-2">
        <!-- Filter Button with Dropdown -->
        <div class="relative">
          <button 
            class="p-2 rounded-lg hover:bg-gray-100 transition-colors duration-200" 
            on:click={handleFilter}
          >
            <svg
              class="w-6 h-6"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z"
              />
            </svg>
          </button>
          
          <!-- Dropdown Menu -->
          {#if showFilterDropdown}
            <div class="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-gray-200 z-20">
              <button
                class="w-full text-left px-4 py-3 hover:bg-gray-50 transition-colors duration-200 border-b border-gray-100"
                on:click={handlePotentialSavings}
              >
                <span class="text-sm font-medium text-gray-900">Potential Savings</span>
              </button>
              <button
                class="w-full text-left px-4 py-3 hover:bg-gray-50 transition-colors duration-200"
                on:click={handleDeliveryDate}
              >
                <span class="text-sm font-medium text-gray-900">Delivery Date</span>
              </button>
            </div>
          {/if}
        </div>
        
        <!-- Create New Cart Button -->
        <button class="p-2 -mr-2" on:click={handleCreateNewCart}>
          <svg
            class="w-6 h-6"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M12 4v16m8-8H4"
            />
          </svg>
        </button>
      </div>
    </div>
  </div>
</div>

  <!-- Instructions -->
  <div class="px-4 py-4">
    <p class="text-sm text-gray-600 text-center">
      Join existing shopping carts to save on delivery
    </p>
  </div>

  <!-- Shopping Carts List -->
  <div class="px-4 space-y-4">
    {#each shoppingCarts as cart (cart.id)}
    <div class="relative bg-white rounded-xl shadow-sm p-4 transition-all duration-200 hover:shadow-md">
      <!-- AVATAR ROW: first letters of each username -->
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
        <!-- Header Row -->
        <div class="flex items-center justify-between mb-3">
          <div class="flex items-center space-x-3">
            <div
              class="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center"
            >
              <svg
                class="w-6 h-6 text-blue-600"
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
            <div>
              <p class="text-sm text-gray-500">Delivered by</p>
              <h3 class="text-m font-bold text-gray-900">
                {formatDate(cart.delivery_at)}, {new Date(
                  cart.delivery_at,
                ).toLocaleTimeString("en-US", {
                  hour: "2-digit",
                  minute: "2-digit",
                })}
              </h3>
            </div>
          </div>
        </div>

        <!-- Details Row -->
        <div class="grid grid-cols-4 gap-4 mb-4">
          <!-- Current Total -->
          <div class="text-center">
            <p class="text-xs text-gray-500 mb-1">Current Total</p>
            <p class="text-l font-medium text-gray-900">
              ${cart.total_amount.toFixed(2)}
            </p>
          </div>

          <!-- Free Delivery -->
          <div class="text-center">
            <p class="text-xs text-gray-500 mb-1">Free Delivery</p>
            <div class="flex items-center justify-center">
              {#if cart.has_free_delivery}
                <div class="flex items-center space-x-1 text-green-600">
                  <svg
                    class="w-4 h-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M5 13l4 4L19 7"
                    />
                  </svg>
                  <span class="text-sm font-medium">Yes</span>
                </div>
              {:else}
                <div class="flex items-center space-x-1 text-red-500">
                  <svg
                    class="w-4 h-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M6 18L18 6M6 6l12 12"
                    />
                  </svg>
                  <span class="text-sm font-medium">No</span>
                </div>
              {/if}
            </div>
          </div>

          <!-- Potential Savings -->
          <div class="text-center">
            <p class="text-xs text-gray-500 mb-1">Potential Savings</p>
            <p class="text-l font-medium text-green-600">
              ${cart.potential_savings.toFixed(2)}
            </p>
          </div>
          <!-- Order By -->
          <div class="text-center">
            <p class="text-xs text-gray-500 mb-1">Order by</p>
            <p class="text-sm font-medium text-gray-900">
              {formatDateWithoutYear(cart.order_at)}, {new Date(
                cart.order_at,
              ).toLocaleTimeString("en-US", {
                hour: "2-digit",
                minute: "2-digit",
              })}
            </p>
          </div>
        </div>

        <!-- Action Button -->
        {#if cart.is_added}
          <button
            class="w-full bg-pink-600 hover:bg-pink-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200 shadow-sm"
            on:click={() => alert("Already added! Temp")}
          >
            Already Added
          </button>
        {:else}
          <!-- we shld only set is_added to true when user presses 'confirm add to cart' -->
          <button
            class="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200 shadow-sm"
            on:click={() => handleAddToCart(cart.id)}
          >
            Add to This Cart
          </button>
        {/if}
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

  <!-- Create New Cart FAB (alternative option) -->
  <div class="fixed bottom-6 right-6 z-50">
    <button
      class="w-14 h-14 bg-green-600 hover:bg-green-700 text-white rounded-full shadow-lg hover:shadow-xl transition-all duration-200 flex items-center justify-center"
      on:click={handleCreateNewCart}
    >
      <svg
        class="w-6 h-6"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M12 4v16m8-8H4"
        />
      </svg>
    </button>
  </div>
</div>

<style>
  /* Additional custom styles if needed */
</style>
