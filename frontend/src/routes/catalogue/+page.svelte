<script>
  import { baseURL } from "$lib/constants";
  import { onMount } from "svelte";
  import GrocerySummary from "$lib/GrocerySummary.svelte";
  import GrocerySidebar from "$lib/GrocerySidebar.svelte";
  import { cartId, userId, basketId } from "$lib/stores";

  // Sample data - replace with actual API call
  let products = [];
  let filteredProducts = [];
  let selectedCategory = "All";
  let showOffersOnly = false;
  let quantities = {};

  let basketInfo = null;
  let sharedCartInfo = null;
  let userBasketItems = [];
  let sharedCartItems = [];

  const categories = [
    "All",
    "Dairy",
    "Poultry",
    "Greens",
    "Fruits",
    "Sauces",
    "Miscellaneous",
  ];

  async function searchUsers(name) {
    const res = await fetch(`${baseURL}/users/search/?name=${name}`);
    const data = await res.json();
    console.log("Users found:", data);
    return data[0];
  }

  async function getItemsInBasket(basketId) {
    const response = await fetch(`${baseURL}/baskets/${basketId}/items`);
    return await response.json();
  }
  async function getBasketItem(productId, basketId){
    const response = await fetch(`${baseURL}/baskets/${basketId}/items`);

  }

  onMount(async () => {
    cartId.set("85315d1d-b0f9-46b5-9283-db4ad6762e06"); // TODO: Fetch cart id
    const superuser = await searchUsers("kelly");
    userId.set(superuser.id);
    console.log(`Setting userId to: ${superuser.id}`);
    const basketData = await (await fetch(`${baseURL}/baskets/`)).json();
    basketId.set(basketData[0].id); // Set the first basket ID as default TODO: add user id
    console.log("Basket ID set:", $basketId);

    fetchUserBasket();
    fetchSharedCart();

    try {
      const response = await fetch(`${baseURL}/shared-carts/`);
      console.log(response);
      if (!response.ok) throw new Error("Failed to fetch carts");

      const data = await response.json();
      let shoppingCarts = data;
      console.log("CARTS", shoppingCarts);
      cartId.set(shoppingCarts[0].id);
    } catch (error) {
      console.error("Error fetching carts:", error);
    }

    try {
      const res = await fetch(`${baseURL}/products/`);
      if (!res.ok) throw new Error(`fetch error ${res.status}`);
      products = await res.json();
    } catch (err) {
      console.error("Failed to load products:", err);
      products = [];
    }

    filteredProducts = products;

    // Initialize quantities
    products.forEach((product) => {
      quantities[product.id] = 0;
    });
  });

  function filterProducts() {
    let filtered = products;

    // Filter by category
    if (selectedCategory !== "All") {
      filtered = filtered.filter(
        (product) => product.category === selectedCategory,
      );
    }

    // Filter by offers
    if (showOffersOnly) {
      filtered = filtered.filter((product) => product.offer);
    }

    filteredProducts = filtered;
  }

  function selectCategory(category) {
    selectedCategory = category;
    filterProducts();
  }

  function toggleOffers() {
    showOffersOnly = !showOffersOnly;
    filterProducts();
  }

  // function increaseQuantity(productId) {
  //   quantities[productId] = (quantities[productId] || 0) + 1;
  // }

  function findItem(productId) {
    return userBasketItems.find(i => i.product.id === productId);
  }
  
  async function increaseQuantity(product) {
    // compute the new quantity
    const currentItem = findItem(product.id);
    const newQty = currentItem ? currentItem.quantity + 1 : 1;

    try {
      const updated = await updateBasketItem(product.id, newQty);
      // update quantities map (for your totals UI)
      quantities[product.id] = updated.quantity;

      // merge into userBasketItems
      if (currentItem) {
        // replace the old item
        userBasketItems = userBasketItems.map(i =>
          i.id === updated.id ? updated : i
        );
      } else {
        // add brand new
        userBasketItems = [...userBasketItems, updated];
      }
      console.log(
        `[Basket] + 1 ${product.base_name}: now quantity=${updated.quantity}`
      );
    } catch (err) {
      console.error(err);
      console.log("bad request here")
      // optional: show a toast or rollback your optimistic UI change
    }
  }

  async function decreaseQuantity(product) {
    const currentItem = findItem(product.id);
    if (!currentItem) return;

    const newQty = currentItem.quantity - 1;

    try {
      if (newQty <= 0) {
        // delete on backend, then drop locally
        await deleteBasketItem(currentItem.id);
        delete quantities[product.id];
        userBasketItems = userBasketItems.filter(i => i.id !== currentItem.id);
      } else {
        // just update the quantity
        const updated = await updateBasketItem(product.id, newQty);
        quantities[product.id] = updated.quantity;
        userBasketItems = userBasketItems.map(i =>
          i.id === updated.id ? updated : i
        );
      }
    } catch (err) {
      console.error(err);
    }
  }

  // function decreaseQuantity(productId) {
  //   if (quantities[productId] > 0) {
  //     quantities[productId] = quantities[productId] - 1;
  //   }
  // }

  function getOfferBadgeColor(offer) {
    switch (offer) {
      case "3 for 2":
        return "bg-gradient-to-r from-red-500 to-pink-500";
      case "4 for 3":
        return "bg-gradient-to-r from-orange-500 to-yellow-500";
      default:
        return "bg-gradient-to-r from-green-500 to-blue-500";
    }
  }
  async function fetchUserBasket() {
    if (!$basketId) return;

    try {
      // Fetch user's basket items
      const itemsResponse = await fetch(
        `${baseURL}/baskets/${$basketId}/items`,
      );
      if (!itemsResponse.ok) throw new Error("Failed to fetch basket items");
      userBasketItems = await itemsResponse.json();
      console.log("Users basket", userBasketItems);
      // Fetch basket info
      const basketResponse = await fetch(`${baseURL}/baskets/${$basketId}/`);
      if (!basketResponse.ok) throw new Error("Failed to fetch basket info");
      basketInfo = await basketResponse.json();
    } catch (err) {
      console.error("Error fetching user basket:", err);
      throw err;
    }
  }

  async function fetchSharedCart() {
    console.log("Fetch shared cart");
    if (!$cartId) return;

    try {
      // Fetch shared cart items
      const itemsResponse = await fetch(
        `${baseURL}/shared-carts/${$cartId}/items`,
      );

      if (!itemsResponse.ok)
        throw new Error("Failed to fetch shared cart items");
      sharedCartItems = await itemsResponse.json();
      console.log("Shared cart:", sharedCartItems);
      // Fetch shared cart info
      const cartResponse = await fetch(`${baseURL}/shared-carts/${$cartId}/`);
      if (!cartResponse.ok) throw new Error("Failed to fetch shared cart info");
      sharedCartInfo = await cartResponse.json();
    } catch (err) {
      console.error("Error fetching shared cart:", err);
      throw err;
    }
  }

  async function updateBasketItem(productId, itemQuantity) {
  // see if we already have an item in our local list
    console.log(userBasketItems, productId)
    const existing = userBasketItems.find(i => i.product.id === productId);
    console.log("EXISTING basket item:", existing)
    if (existing) {
      // PATCH to update quantity
      const res = await fetch(
        `${baseURL}/basket-items/${existing.id}/`,
        {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ itemQuantity })
        }
      );
      if (!res.ok) throw new Error('Failed to update item');
      return await res.json();
    } else {
      // POST to create a brand-new BasketItem
      
      const res = await fetch(
        `${baseURL}/baskets/${$basketId}/itemscreate/`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ 
            basket: $basketId,
            product_id: productId, 
            quantity: itemQuantity })
        }
      );
      if (!res.ok) {
          const errorData = await res.json();
          console.error('Full error response:', errorData);
          console.error('Status:', res.status);
          console.error('Status text:', res.statusText);
          throw new Error(`Failed to create item: ${JSON.stringify(errorData)}`);
      };
      return await res.json();
    }
  }

  async function deleteBasketItem(itemId) {
    const res = await fetch(
      `${baseURL}/basket-items/${itemId}/`,
      { method: 'DELETE' }
    );
    if (!res.ok) throw new Error('Failed to delete item');
  }

</script>



<div class="flex items-center" >
  
<div class="min-h-screen bg-gray-50 p-4">
  <div class="max-w-7xl mx-auto">
    
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-4xl font-bold text-gray-900 mb-2">Fresh Groceries</h1>
      <p class="text-gray-600">Quality products delivered to your door</p>
    </div>

    <!-- Filter Section -->
    <div class="mb-8 bg-white rounded-lg shadow-sm p-6">
      <div
        class="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4"
      >
        <!-- Category Filters -->
        <div class="flex flex-wrap gap-2">
          <span class="text-sm font-medium text-gray-700 mr-3 py-2"
            >Categories:</span
          >
          {#each categories as category}
            <button
              class="px-4 py-2 rounded-full text-sm font-medium transition-all duration-200 {selectedCategory ===
              category
                ? 'bg-blue-600 text-white shadow-md'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'}"
              on:click={() => selectCategory(category)}
            >
              {category}
            </button>
          {/each}
        </div>

        <!-- Offers Toggle -->
        <div class="flex items-center gap-3">
          <span class="text-sm font-medium text-gray-700"
            >Show offers only:</span
          >
          <button
            class="relative inline-flex h-6 w-11 items-center rounded-full transition-colors {showOffersOnly
              ? 'bg-blue-600'
              : 'bg-gray-200'}"
            on:click={toggleOffers}
          >
            <span
              class="inline-block h-4 w-4 transform rounded-full bg-white transition-transform {showOffersOnly
                ? 'translate-x-6'
                : 'translate-x-1'}"
            ></span>
          </button>
        </div>
      </div>
    </div>

    <!-- Products Grid -->
    <div
      class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6"
    >
      {#each filteredProducts as product (product.id)}
        <div
          class="bg-white rounded-xl shadow-sm hover:shadow-lg transition-all duration-300 overflow-hidden {product.offer
            ? 'ring-2 ring-orange-200'
            : ''}"
        >
          <!-- Offer Badge -->
          {#if product.offer}
            <div class="relative">
              <img
                src={product.image_url ||
                  "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                alt={product.base_name}
                class="w-full h-48 object-cover"
              />
              <div
                class="absolute top-3 right-3 {getOfferBadgeColor(
                  product.offer,
                )} text-white px-3 py-1 rounded-full text-xs font-bold shadow-lg"
              >
                {product.offer}
              </div>
            </div>
          {:else}
            <img
              src={product.image_url ||
                "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
              alt={product.base_name}
              class="w-full h-48 object-cover"
            />
          {/if}

          <!-- Product Info -->
          <div class="p-5">
            <div class="mb-3">
              <h3 class="text-lg font-semibold text-gray-900 mb-1">
                {product.base_name}
              </h3>
              <p class="text-sm text-gray-500">
                {product.unit_quantity}{product.unit_label === "kg"
                  ? "g"
                  : " " + product.unit_label}
              </p>
              <span
                class="inline-block px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded-full mt-2"
              >
                {product.category}
              </span>
            </div>

            <div class="flex items-center justify-between mb-4">
              <div class="text-2xl font-bold text-gray-900">
                £{product.base_price}
              </div>
            </div>

            <!-- Quantity Controls -->
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-3">
                <button
                  class="w-8 h-8 rounded-full flex items-center justify-center transition-colors
                  {quantities[product.id] === 0
                    ? 'bg-gray-100 opacity-50 cursor-not-allowed'
                    : 'bg-blue-600 hover:bg-blue-700'}"
                  on:click={() => decreaseQuantity(product)}
                  disabled={quantities[product.id] === 0}
                >
                  <svg
                    class="w-4 h-4 {quantities[product.id] === 0 ? 'text-gray-600' : 'text-white'}"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M20 12H4"
                    />
                  </svg>
                </button>

                <span
                  class="text-lg font-semibold text-gray-900 min-w-[2rem] text-center"
                >
                  {quantities[product.id] || 0}
                </span>

                <button
                  class="w-8 h-8 rounded-full bg-blue-600 hover:bg-blue-700 flex items-center justify-center transition-colors"
                  on:click={() => increaseQuantity(product)}
                >
                  <svg
                    class="w-4 h-4 text-white"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M12 6v6m0 0v6m0-6h6m-6 0H6"
                    />
                  </svg>
                </button>
              </div>

              {#if quantities[product.id] > 0}
                <div class="text-sm text-gray-600">
                  Total: £{(
                    product.base_price * quantities[product.id]
                  ).toFixed(2)}
                </div>
              {/if}
            </div>
          </div>
        </div>
      {/each}
    </div>

    <!-- Empty State -->
    {#if filteredProducts.length === 0}
      <div class="text-center py-12">
        <div class="text-gray-400 mb-4">
          <svg
            class="w-16 h-16 mx-auto"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="1"
              d="M20 7l-8-4-8 4m16 0l-8 4.01L4 7m16 0v10l-8 4-8-4V7"
            />
          </svg>
        </div>
        <h3 class="text-lg font-medium text-gray-900 mb-2">
          No products found
        </h3>
        <p class="text-gray-500">
          Try adjusting your filters to see more products.
        </p>
      </div>
    {/if}

    <!-- Cart Summary (if items selected) -->
    {#if Object.values(quantities).some((qty) => qty > 0)}
      <div
        class="fixed bottom-6 right-6 bg-blue-600 text-white p-4 rounded-lg shadow-lg"
      >
        <div class="text-sm font-medium">
          Items in cart: {Object.values(quantities).reduce(
            (sum, qty) => sum + qty,
            0,
          )}
        </div>
        <div class="text-lg font-bold">
          Total: £{Object.entries(quantities)
            .reduce((total, [productId, qty]) => {
              const product = products.find((p) => p.id === productId);
              return total + (product ? product.base_price * qty : 0);
            }, 0)
            .toFixed(2)}
        </div>
      </div>
    {/if}
  </div>
</div>
<GrocerySidebar
  {userBasketItems}
  {sharedCartItems}
  {basketInfo}
  {sharedCartInfo}
/>

</div>
