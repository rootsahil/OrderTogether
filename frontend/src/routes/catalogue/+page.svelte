<script>
  import { onMount } from "svelte";
  import { baseURL } from "$lib/constants";
  import GrocerySidebar from "$lib/components/GrocerySidebar.svelte";
  import { cartId, userId, basketId, sidebarIsVisible } from "$lib/stores";

  // Sample data - replace with actual API call
  let products = [];
  let filteredProducts = [];
  let selectedCategories = [];
  let showOffersOnly = false;
  $: quantities = {};

  let basketInfo = null;
  let sharedCartInfo = null;
  let userBasketItems = [];
  let otherUserItems = [];
  let allParticipants = []; // Renamed from 'participants' for clarity in this context
  let otherParticipants = [];
  let suggestionsBreakdown = {};
  $: cartItems = applyDiscountsToCartItems([
    ...userBasketItems,
    ...otherUserItems,
  ]);
  $: {
    otherParticipants = allParticipants.filter((p) => p.id !== $basketId);
    updateParticipantData(cartItems);
    console.log("Current otherParticipants:", otherParticipants);
  }

  let categories = [];

  function formatUnit(qty, label) {
    const n = Number(qty);
    if (label === "kg") {
      if (n < 1) {
        const g = Math.round(n * 1000);
        return `${g} g`;
      } else {
        // round to nearest whole
        return `${Math.round(n)} kg`;
      }
    }
    if (label === "pc") {
      return `${Math.round(n)} pc`;
    }
    // fallback, if you add 'g' as a unit_label later, it'll just show decimals
    return `${n} ${label}`;
  }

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

  async function createParticipantView(basketId) {
    try {
      // Fetch basket details (to get user name)
      const basketResponse = await fetch(`${baseURL}/baskets/${basketId}`);
      if (!basketResponse.ok) {
        throw new Error(`Failed to fetch basket details for ${basketId}`);
      }
      const basket = await basketResponse.json();
      const userName = basket.user;

      const items = await getItemsInBasket(basketId);

      // Calculate total for this participant's personal items
      const participantTotal = items.reduce((sum, item) => {
        return sum + parseFloat(item.unit_price) * item.quantity;
      }, 0);

      // Add this participant's data to the main 'allParticipants' array
      allParticipants = [
        ...allParticipants,
        {
          name: userName,
          id: basketId,
          items: items,
          total: participantTotal,
        },
      ];
    } catch (error) {
      console.error(`Error creating participant view for ${basketId}:`, error);
    }
  }
  async function toggleCanShare(product) {
    const item = findItem(product.id);
    if (!item) return;
    const newCanShare = !item.can_share;
    try {
      // PATCH just the can_share field
      const updated = await updateBasketItem(product.id, item.quantity, {
        can_share: newCanShare,
      });
      // update local state
      item.can_share = updated.can_share;
      userBasketItems = [...userBasketItems];
      // re-fetch suggestions
      await fetchSuggestions();
    } catch (e) {
      console.error("Failed to toggle sharing:", e);
    }
  }
  async function fetchSuggestions() {
    if (!$cartId) return;
    try {
      // This endpoint now returns the item-centric breakdown directly
      const response = await fetch(`${baseURL}/suggestions/check-on-update/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ cart_id: $cartId }),
      });

      if (!response.ok) {
        console.error("Suggestion check API call failed:", response.status);
        suggestionsBreakdown = {}; // Clear out old suggestions on failure
        return;
      }

      const breakdown = await response.json();

      if (breakdown && Object.keys(breakdown).length > 0) {
        suggestionsBreakdown = breakdown;
        console.log("Updated Suggestions Breakdown:", suggestionsBreakdown);
      } else {
        suggestionsBreakdown = {}; // Clear old suggestions if none are found
        console.log("No new suggestions found.");
      }
    } catch (error) {
      console.error("Error during fetchSuggestions:", error);
      suggestionsBreakdown = {}; // Ensure clean state on error
    }
  }

  function applyDiscountsToCartItems(cartItems) {
    // Group items by product ID
    const itemsByProduct = {};

    cartItems.forEach((item) => {
      const productId = item.product.id;
      if (!itemsByProduct[productId]) {
        itemsByProduct[productId] = [];
      }
      itemsByProduct[productId].push(item);
    });

    // Apply discounts for each product group
    Object.keys(itemsByProduct).forEach((productId) => {
      const items = itemsByProduct[productId];
      const product = items[0].product;

      // Skip if no offer
      if (!product.offer) return;

      // Parse offer (e.g., "4 for £3" -> buy 4, pay £3 total)
      const offerMatch = product.offer.match(/(\d+)\s+for\s+£?(\d+(?:\.\d+)?)/);
      if (!offerMatch) return;

      const buyQuantity = parseInt(offerMatch[1]);
      const totalPayAmount = parseFloat(offerMatch[2]);

      // Group items by user (assuming each item has a user identifier)
      // If items don't have user info, we'll use basket ID as proxy
      const itemsByUser = {};
      items.forEach((item) => {
        const userKey = item.basket; // Using basket as user identifier
        if (!itemsByUser[userKey]) {
          itemsByUser[userKey] = [];
        }
        itemsByUser[userKey].push(item);
      });

      // Step 1: Apply individual user discounts first
      let processedItems = [];
      let remainingItems = [];

      Object.keys(itemsByUser).forEach((userKey) => {
        const userItems = itemsByUser[userKey];
        // Sort user's items by earliest added_at
        userItems.sort((a, b) => new Date(a.added_at) - new Date(b.added_at));

        const userTotalQty = userItems.reduce(
          (sum, item) => sum + item.quantity,
          0,
        );
        const userDiscountSets = Math.floor(userTotalQty / buyQuantity);
        const userDiscountedItems = userDiscountSets * buyQuantity;

        if (userDiscountSets > 0) {
          console.log(
            `\n👤 USER DISCOUNT: ${product.base_name} (User: ${userKey})`,
          );
          console.log(`   User's quantity: ${userTotalQty}`);
          console.log(`   User's discount sets: ${userDiscountSets}`);

          // Apply discount to this user's items
          let userProcessedQty = 0;
          userItems.forEach((item, index) => {
            const itemStartPos = userProcessedQty;
            const itemEndPos = userProcessedQty + item.quantity;
            const originalPrice = parseFloat(item.unit_price);

            if (itemStartPos >= userDiscountedItems) {
              // No discount for this item
              item.discounted_unit_price = originalPrice;
              remainingItems.push(item);
            } else if (itemEndPos <= userDiscountedItems) {
              // Full discount
              const discountedUnitPrice = totalPayAmount / buyQuantity;
              item.discounted_unit_price = discountedUnitPrice;
              processedItems.push(item);

              console.log(
                `     Item ${index + 1}: Qty ${item.quantity} - INDIVIDUAL DISCOUNT`,
              );
              console.log(
                `       Before: £${originalPrice.toFixed(2)} each = £${(originalPrice * item.quantity).toFixed(2)} total`,
              );
              console.log(
                `       After:  £${item.discounted_unit_price.toFixed(2)} each = £${(item.discounted_unit_price * item.quantity).toFixed(2)} total`,
              );
              console.log(
                `       Saved:  £${((originalPrice - item.discounted_unit_price) * item.quantity).toFixed(2)}`,
              );
            } else {
              // Partial discount
              const discountedQty = userDiscountedItems - itemStartPos;
              const regularQty = item.quantity - discountedQty;

              const discountedUnitPrice = totalPayAmount / buyQuantity;
              const totalCost =
                discountedQty * discountedUnitPrice +
                regularQty * originalPrice;
              item.discounted_unit_price = totalCost / item.quantity;
              processedItems.push(item);

              console.log(
                `     Item ${index + 1}: Qty ${item.quantity} - PARTIAL INDIVIDUAL DISCOUNT`,
              );
              console.log(
                `       ${discountedQty} items at £${discountedUnitPrice.toFixed(2)} each = £${(discountedQty * discountedUnitPrice).toFixed(2)}`,
              );
              console.log(
                `       ${regularQty} items at £${originalPrice.toFixed(2)} each = £${(regularQty * originalPrice).toFixed(2)}`,
              );
              console.log(
                `       Before: £${originalPrice.toFixed(2)} each = £${(originalPrice * item.quantity).toFixed(2)} total`,
              );
              console.log(
                `       After:  £${item.discounted_unit_price.toFixed(2)} each = £${(item.discounted_unit_price * item.quantity).toFixed(2)} total`,
              );
              console.log(
                `       Saved:  £${(originalPrice * item.quantity - item.discounted_unit_price * item.quantity).toFixed(2)}`,
              );
            }

            userProcessedQty += item.quantity;
          });
        } else {
          // User doesn't qualify for individual discount, add all items to remaining
          userItems.forEach((item) => {
            item.discounted_unit_price = parseFloat(item.unit_price);
            remainingItems.push(item);
          });
        }
      });

      // Step 2: Apply shared discounts to remaining items
      if (remainingItems.length > 0) {
        // Sort remaining items by earliest added_at across all users
        remainingItems.sort(
          (a, b) => new Date(a.added_at) - new Date(b.added_at),
        );

        const remainingTotalQty = remainingItems.reduce(
          (sum, item) => sum + item.quantity,
          0,
        );
        const sharedDiscountSets = Math.floor(remainingTotalQty / buyQuantity);
        const sharedDiscountedItems = sharedDiscountSets * buyQuantity;

        if (sharedDiscountSets > 0) {
          console.log(`\n🤝 SHARED DISCOUNT: ${product.base_name}`);
          console.log(`   Remaining quantity: ${remainingTotalQty}`);
          console.log(`   Shared discount sets: ${sharedDiscountSets}`);

          let sharedProcessedQty = 0;
          remainingItems.forEach((item, index) => {
            const itemStartPos = sharedProcessedQty;
            const itemEndPos = sharedProcessedQty + item.quantity;
            const originalPrice = parseFloat(item.unit_price);

            if (itemStartPos >= sharedDiscountedItems) {
              // No shared discount
              // Price already set to original price above
            } else if (itemEndPos <= sharedDiscountedItems) {
              // Full shared discount
              const discountedUnitPrice = totalPayAmount / buyQuantity;
              item.discounted_unit_price = discountedUnitPrice;

              console.log(
                `     Item ${index + 1}: Qty ${item.quantity} - SHARED DISCOUNT`,
              );
              console.log(
                `       Before: £${originalPrice.toFixed(2)} each = £${(originalPrice * item.quantity).toFixed(2)} total`,
              );
              console.log(
                `       After:  £${item.discounted_unit_price.toFixed(2)} each = £${(item.discounted_unit_price * item.quantity).toFixed(2)} total`,
              );
              console.log(
                `       Saved:  £${((originalPrice - item.discounted_unit_price) * item.quantity).toFixed(2)}`,
              );
            } else {
              // Partial shared discount
              const discountedQty = sharedDiscountedItems - itemStartPos;
              const regularQty = item.quantity - discountedQty;

              const discountedUnitPrice = totalPayAmount / buyQuantity;
              const totalCost =
                discountedQty * discountedUnitPrice +
                regularQty * originalPrice;
              item.discounted_unit_price = totalCost / item.quantity;

              console.log(
                `     Item ${index + 1}: Qty ${item.quantity} - PARTIAL SHARED DISCOUNT`,
              );
              console.log(
                `       ${discountedQty} items at £${discountedUnitPrice.toFixed(2)} each = £${(discountedQty * discountedUnitPrice).toFixed(2)}`,
              );
              console.log(
                `       ${regularQty} items at £${originalPrice.toFixed(2)} each = £${(regularQty * originalPrice).toFixed(2)}`,
              );
              console.log(
                `       Before: £${originalPrice.toFixed(2)} each = £${(originalPrice * item.quantity).toFixed(2)} total`,
              );
              console.log(
                `       After:  £${item.discounted_unit_price.toFixed(2)} each = £${(item.discounted_unit_price * item.quantity).toFixed(2)} total`,
              );
              console.log(
                `       Saved:  £${(originalPrice * item.quantity - item.discounted_unit_price * item.quantity).toFixed(2)}`,
              );
            }

            sharedProcessedQty += item.quantity;
          });
        }
      }

      // Final summary
      const allProcessedItems = [...processedItems, ...remainingItems];
      if (
        allProcessedItems.some(
          (item) => item.discounted_unit_price !== parseFloat(item.unit_price),
        )
      ) {
        const totalOriginalCost = allProcessedItems.reduce(
          (sum, item) => sum + parseFloat(item.unit_price) * item.quantity,
          0,
        );
        const totalDiscountedCost = allProcessedItems.reduce(
          (sum, item) => sum + item.discounted_unit_price * item.quantity,
          0,
        );
        const totalSavings = totalOriginalCost - totalDiscountedCost;

        console.log(`\n📊 FINAL SUMMARY for ${product.base_name}:`);
        console.log(
          `   Total before discount: £${totalOriginalCost.toFixed(2)}`,
        );
        console.log(
          `   Total after discount:  £${totalDiscountedCost.toFixed(2)}`,
        );
        console.log(`   Total savings:         £${totalSavings.toFixed(2)}`);
        console.log(`   ✅ All discounts applied successfully!\n`);
      }
    });

    return cartItems;
  }
  onMount(async () => {
    // --- Initial Setup (unchanged) ---
    categories = await (await fetch(`${baseURL}/products/categories/`)).json();
    const superuser = await searchUsers("kelly");
    userId.set(superuser.id);
    const cartResponse = await (await fetch(`${baseURL}/shared-carts/`)).json();
    cartId.set(cartResponse[0].id);

    // --- Data Fetching with Promise.all ---

    // Get the list of baskets first
    const basketData = await (await fetch(`${baseURL}/baskets/`)).json();
    basketId.set(basketData[0].id); // Set the first basket ID

    // 1. Create an array to hold all our data-fetching promises
    const initialFetchPromises = [];

    // Add the promise for fetching the user's own basket and the shared cart info
    initialFetchPromises.push(fetchUserBasket());
    initialFetchPromises.push(fetchSharedCart());

    // Add a promise for each participant's basket
    for (const basket of basketData) {
      initialFetchPromises.push(createParticipantView(basket.id));
    }

    // Add the promise for fetching all products
    initialFetchPromises.push(
      (async () => {
        const res = await fetch(`${baseURL}/products/`);
        if (!res.ok) throw new Error(`fetch error ${res.status}`);
        products = await res.json();
        filteredProducts = products;
      })(),
    );

    // 2. Wait for ALL of the above fetches to complete
    try {
      await Promise.all(initialFetchPromises);
      console.log("✅ All initial data has been fetched successfully.");
    } catch (err) {
      console.error("Error during initial data fetch:", err);
      // Handle error state if necessary
      return;
    }

    // 3. NOW, all data is loaded. Manually trigger the discount logic.
    // The reactive `cartItems` variable is now guaranteed to be complete.
    cartItems = applyDiscountsToCartItems(cartItems);
    updateParticipantData(cartItems);
    await fetchSuggestions();
    // 4. Trigger Svelte's reactivity by re-assigning the source arrays.
    // This ensures the sidebar and other components update with the initial discounted values.
    userBasketItems = [...userBasketItems];
    allParticipants = [...allParticipants];

    // Initialize quantities for the UI after products and basket items are loaded
    products.forEach((product) => {
      const currentItem = findItem(product.id);
      quantities[product.id] = currentItem ? currentItem.quantity : 0;
    });
  });
  /*
  // Multi-select categories version
  function filterProducts() {
    let filtered = products;

    // Multi-category filter (ignore "All" if present)
    if (selectedcategories.length > 0 && !selectedcategories.includes("All")) {
      filtered = filtered.filter((product) =>
        selectedcategories.includes(product.category)
      );
    }

    // Filter by offers
    if (showOffersOnly) {
      filtered = filtered.filter((product) => product.offer);
    }

    // De-duplicate by product.id
    const unique = new Map();
    filtered.forEach((p) => unique.set(p.id, p));
    filteredProducts = Array.from(unique.values());
  }
  */

  function filterProducts() {
    let filtered = products;

    // Multi-category filter
    if (selectedCategories.length > 0) {
      filtered = filtered.filter((product) =>
        selectedCategories.includes(product.category),
      );
    }

    // Filter by offers
    if (showOffersOnly) {
      filtered = filtered.filter((product) => product.offer);
    }

    // De-duplicate by product.id
    const unique = new Map();
    filtered.forEach((p) => unique.set(p.id, p));
    filteredProducts = Array.from(unique.values());
  }

  function selectCategory(category) {
    if (category === "All") {
      // Clear all selected categories to show all products
      selectedCategories = [];
    } else {
      // Toggle the category in the selectedCategories array
      if (selectedCategories.includes(category)) {
        // Remove category if already selected
        selectedCategories = selectedCategories.filter((c) => c !== category);
      } else {
        // Add category if not selected
        selectedCategories = [...selectedCategories, category];
      }
    }
    filterProducts();
  }

  function toggleOffers() {
    showOffersOnly = !showOffersOnly;
    filterProducts();
  }

  function findItem(productId) {
    return userBasketItems.find((i) => i.product.id === productId);
  }

  function getParticipantsWithProduct(productId) {
    if (!otherParticipants) return [];
    return otherParticipants.filter((participant) =>
      participant.items.some((item) => item.product.id === productId),
    );
  }

  function getTotalQuantityFromOthers(productId) {
    if (!otherParticipants) return 0;

    // Use reduce to sum up the quantities from each participant
    return otherParticipants.reduce((totalQty, participant) => {
      const itemInCart = participant.items.find(
        (item) => item.product.id === productId,
      );
      // Add the item's quantity to the total, or 0 if they don't have it
      return totalQty + (itemInCart ? itemInCart.quantity : 0);
    }, 0);
  }

  async function checkForGroupedBuySuggestion(productId) {
    // Make sure we have the basketId from the Svelte store before proceeding
    if (!$basketId) return;

    try {
      // Call the new endpoint you created
      const response = await fetch(`${baseURL}/suggestions/check-on-update/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          cart_id: $cartId,
        }),
      });

      if (!response.ok) {
        // Handle cases where the API call itself fails (e.g., 500 server error)
        console.error(
          "Suggestion check API call failed with status:",
          response.status,
        );
        return;
      }

      const suggestion = await response.json();

      // Your API returns an empty object {} if no suggestion is found.
      // We check if the returned object has any keys.
      if (suggestion && Object.keys(suggestion).length > 0) {
        // --- THIS IS THE SUCCESS CASE ---
        // A suggestion was found, so we print it to the console as requested.
        console.log("Grouped Buy Suggestion Found:", suggestion);
      } else {
        // This is useful for debugging to confirm the check ran but found nothing.
        console.log(
          "Suggestion check ran successfully, but no new suggestion was found.",
        );
      }
    } catch (error) {
      // This will catch network errors (e.g., server is down)
      console.error("Error during checkForGroupedBuySuggestion fetch:", error);
    }
  }

  async function increaseQuantity(product) {
    // compute the new quantity
    const currentItem = findItem(product.id);
    const newQty = currentItem ? currentItem.quantity + 1 : 1;
    console.log("Current item:", currentItem, "New quantity:", newQty);
    try {
      const updated = await updateBasketItem(product.id, newQty);
      console.log("Updated:", updated);
      // update quantities map (for your totals UI)
      quantities[product.id] = updated.quantity;

      // merge into userBasketItems
      if (currentItem) {
        // replace the old item
        userBasketItems = userBasketItems.map((i) =>
          i.id === updated.id ? updated : i,
        );
      } else {
        // add brand new
        userBasketItems = [...userBasketItems, updated];
      }
      console.log(
        `[Basket] + 1 ${product.base_name}: now quantity=${updated.quantity}`,
      );
      await fetchSuggestions();
    } catch (err) {
      console.error(err);
      console.log("bad request here");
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
        // Trigger button reactivity by setting to 0
        quantities[product.id] = 0;
        // Force Svelte reactivity
        quantities = { ...quantities };
        delete quantities[product.id];
        userBasketItems = userBasketItems.filter(
          (i) => i.id !== currentItem.id,
        );
      } else {
        // just update the quantity
        const updated = await updateBasketItem(product.id, newQty);
        quantities[product.id] = updated.quantity;
        userBasketItems = userBasketItems.map((i) =>
          i.id === updated.id ? updated : i,
        );
      }
      await fetchSuggestions();
    } catch (err) {
      console.error(err);
    }
  }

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
      otherUserItems = (await itemsResponse.json()).filter(
        (item) => item.basket != $basketId,
      );

      console.log("Other user items cart:", otherUserItems);
      // Fetch shared cart info
      const cartResponse = await fetch(`${baseURL}/shared-carts/${$cartId}/`);
      if (!cartResponse.ok) throw new Error("Failed to fetch shared cart info");
      sharedCartInfo = await cartResponse.json();
    } catch (err) {
      console.error("Error fetching shared cart:", err);
      throw err;
    }
  }
  async function updateBasketItem(productId, itemQuantity, extraFields = {}) {
    const existing = userBasketItems.find((i) => i.product.id === productId);
    if (existing) {
      const body = { quantity: itemQuantity, ...extraFields };
      const res = await fetch(`${baseURL}/basket-items/${existing.id}/`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!res.ok) throw new Error("Failed to update item");
      return await res.json();
    } else {
      const body = {
        basket: $basketId,
        product_id: productId,
        quantity: itemQuantity,
        can_share: extraFields.can_share ?? true,
      };
      const res = await fetch(`${baseURL}/baskets/${$basketId}/itemscreate/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!res.ok) throw new Error("Failed to create item");
      return await res.json();
    }
  }

  async function deleteBasketItem(itemId) {
    const res = await fetch(`${baseURL}/basket-items/${itemId}/`, {
      method: "DELETE",
    });
    if (!res.ok) throw new Error("Failed to delete item");
  }
  // NEW FUNCTION TO UPDATE PARTICIPANT DATA
  function updateParticipantData(discountedCartItems) {
    // Create a map of item IDs to their new discounted prices for easy lookup
    const discountedPriceMap = new Map();
    discountedCartItems.forEach((item) => {
      if (item.discounted_unit_price) {
        discountedPriceMap.set(item.id, item.discounted_unit_price);
      }
    });

    // Now, update the allParticipants array
    allParticipants = allParticipants.map((participant) => {
      let newTotal = 0;
      const updatedItems = participant.items.map((item) => {
        const discountedPrice = discountedPriceMap.get(item.id);

        // Create a copied item to avoid unintended side-effects if needed,
        // though direct mutation is fine here since we are recalculating the total.
        const updatedItem = { ...item };

        if (discountedPrice !== undefined) {
          // If a discount was applied, update the item
          updatedItem.discounted_unit_price = discountedPrice;
          newTotal += discountedPrice * item.quantity;
        } else {
          // Otherwise, use the original price for the total calculation
          newTotal += parseFloat(item.unit_price) * item.quantity;
        }
        return updatedItem;
      });

      // Return the updated participant object with the new items and total
      return {
        ...participant,
        items: updatedItems,
        total: newTotal,
      };
    });

    console.log("Updated allParticipants with discounts:", allParticipants);
  }
</script>

<div class="flex min-h-screen">
  {#if !$sidebarIsVisible}
    <button
      aria-label="Open Sidebar"
      class="fixed right-4 top-4 bg-blue-600 text-white p-3 rounded-full shadow-lg hover:bg-blue-700 transition-colors z-40"
      on:click={() => sidebarIsVisible.set(true)}
    >
      <!-- material-symbols:add-shopping-cart-rounded -->
      <svg
        xmlns="http://www.w3.org/2000/svg"
        width="24"
        height="24"
        viewBox="0 0 24 24"
      >
        <path
          fill="#fff"
          d="M11 6H9q-.425 0-.712-.288T8 5t.288-.712T9 4h2V2q0-.425.288-.712T12 1t.713.288T13 2v2h2q.425 0 .713.288T16 5t-.288.713T15 6h-2v2q0 .425-.288.713T12 9t-.712-.288T11 8zM7 22q-.825 0-1.412-.587T5 20t.588-1.412T7 18t1.413.588T9 20t-.587 1.413T7 22m10 0q-.825 0-1.412-.587T15 20t.588-1.412T17 18t1.413.588T19 20t-.587 1.413T17 22M3 4H2q-.425 0-.712-.288T1 3t.288-.712T2 2h1.65q.275 0 .525.15t.375.425L8.525 11h7l3.625-6.5q.125-.25.35-.375T20 4q.575 0 .863.488t.012.987L17.3 11.95q-.275.5-.737.775T15.55 13H8.1L7 15h11q.425 0 .713.288T19 16t-.288.713T18 17H7q-1.125 0-1.713-.975T5.25 14.05L6.6 11.6z"
        />
      </svg>
    </button>
  {/if}

  <div
    class="flex-1 bg-gradient-to-br from-blue-50 via-purple-50 to-pink-50 p-4 transition-all duration-300"
  >
    <div class="max-w-7xl mx-auto">
      <!-- Header -->
      <div class="mb-8">
        <div class="flex items-center gap-3 mb-2">
          <div
            class="p-2 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg shadow-lg"
          >
            <!-- material-symbols:shopping-cart-rounded -->
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="24"
              height="24"
              viewBox="0 0 24 24"
            >
              <path
                fill="#fff"
                d="M7 22q-.825 0-1.412-.587T5 20t.588-1.412T7 18t1.413.588T9 20t-.587 1.413T7 22m10 0q-.825 0-1.412-.587T15 20t.588-1.412T17 18t1.413.588T19 20t-.587 1.413T17 22M5.2 4h14.75q.575 0 .875.513t.025 1.037l-3.55 6.4q-.275.5-.737.775T15.55 13H8.1L7 15h11q.425 0 .713.288T19 16t-.288.713T18 17H7q-1.125 0-1.7-.987t-.05-1.963L6.6 11.6L3 4H2q-.425 0-.712-.288T1 3t.288-.712T2 2h1.625q.275 0 .525.15t.375.425z"
              />
            </svg>
          </div>
          <h1
            class="text-4xl font-bold bg-gradient-to-r from-blue-600 via-purple-600 to-pink-600 bg-clip-text text-transparent"
          >
            Shop Together
          </h1>
        </div>
        <p class="text-gray-600">
          Save more using multi-buy offers and group-buy orders
        </p>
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

            <!-- All button -->
            <button
              class="px-4 py-2 rounded-full text-sm font-medium transition-all duration-200 {selectedCategories.length ===
              0
                ? 'bg-blue-600 text-white shadow-md'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'}"
              on:click={() => selectCategory("All")}
            >
              All
            </button>

            {#each categories as category}
              <button
                class="px-4 py-2 rounded-full text-sm font-medium transition-all duration-200 {selectedCategories.includes(
                  category,
                )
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
              aria-label="Toggle Offers Filter"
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
          {@const participants = getParticipantsWithProduct(product.id)}
          {@const item = findItem(product.id)}
          {@const isShared = Boolean(
            item && suggestionsBreakdown[String(item.id)],
          )}

          <div
            class="bg-white rounded-xl shadow-sm hover:shadow-lg transition-all duration-300 overflow-hidden
            {isShared
              ? 'ring-4 ring-violet-500'
              : product.offer
                ? 'ring-4 ring-green-400'
                : ''}"
          >
            <div class="relative">
              <!-- product image -->
              <img
                src={product.image_url ||
                  "https://images.unsplash.com/photo-1542838132-92c53300491e?w=300&h=200&fit=crop"}
                alt={product.base_name}
                class="w-full h-48 object-contain"
              />

              <!-- category badge top-left -->
              <div
                class="absolute top-3 left-3 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm font-medium shadow-lg"
              >
                {product.category}
              </div>

              <!-- SINGLE badge top-right -->
              {#if isShared}
                <div
                  class="absolute top-3 right-3 bg-gradient-to-r from-violet-500 to-purple-600 text-white px-3 py-1 rounded-full text-sm font-bold shadow-lg"
                >
                  GROUP BUY
                </div>
              {:else if product.offer}
                <div
                  class="absolute top-3 right-3 bg-gradient-to-r from-emerald-500 to-teal-600 text-white px-3 py-1 rounded-full text-sm font-bold shadow-lg"
                >
                  OFFER: {product.offer}
                </div>
              {/if}
            </div>

            <div class="p-6">
              <!-- Product Header with Better Spacing -->
              <div class="mb-6">
                <div class="flex justify-between items-start mb-3">
                  <!-- Left: Name and unit -->
                  <div class="flex-1 pr-4">
                    <h3 class="text-xl font-bold text-gray-900 leading-tight">
                      {product.base_name}
                    </h3>
                    <p class="text-lg font-semibold text-gray-600 mt-1">
                      {formatUnit(product.unit_quantity, product.unit_label)}
                    </p>
                  </div>

                  <!-- Right: Price -->
                  <div class="text-right">
                    <div class="text-2xl font-bold text-gray-900">
                      £{product.base_price}
                    </div>
                  </div>
                </div>

                <!-- Subtotal on its own line, right-aligned -->
                <div class="text-right">
                  {#if quantities[product.id] > 0}
                    <div class="text-lg text-gray-900">
                      Subtotal: £{(
                        product.base_price * quantities[product.id]
                      ).toFixed(2)}
                    </div>
                  {:else}
                    <div class="text-lg text-transparent">
                      <!-- Invisible placeholder to maintain spacing -->
                      Subtotal: £0.00
                    </div>
                  {/if}
                </div>
              </div>

              <!-- Quantity Controls with Better Spacing -->
              <div class="mb-4">
                <!-- Separated quantity controls from total cost -->
                <div class="flex items-center justify-end gap-4 mb-4">
                  <button
                    aria-label="Decrease Quantity"
                    class="w-10 h-10 rounded-full flex items-center justify-center transition-colors
                {quantities[product.id] === 0
                      ? 'bg-gray-100 opacity-50 cursor-not-allowed'
                      : 'bg-blue-600 hover:bg-blue-700'}"
                    on:click={() => decreaseQuantity(product)}
                    disabled={quantities[product.id] === 0}
                  >
                    <svg
                      class="w-4 h-4 {quantities[product.id] === 0
                        ? 'text-gray-600'
                        : 'text-white'}"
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
                    class="text-xl font-semibold text-gray-900 min-w-[3rem] text-center"
                  >
                    {quantities[product.id] || 0}
                  </span>

                  <button
                    aria-label="Increase Quantity"
                    class="w-10 h-10 rounded-full bg-blue-600 hover:bg-blue-700 flex items-center justify-center transition-colors"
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
              </div>

              <!-- Group Participants Section -->
              <div class="mb-3">
                {#if participants.length > 0}
                  <div
                    class="flex items-center gap-3 bg-gray-50 px-4 py-3 rounded-lg border border-gray-100"
                  >
                    <div
                      class="flex -space-x-2"
                      title={participants.map((p) => p.name).join(", ")}
                    >
                      {#each participants as participant (participant.id)}
                        <div
                          class="w-8 h-8 rounded-full bg-blue-100 text-blue-800 flex items-center justify-center border-2 border-white font-bold text-sm"
                        >
                          {participant.name.charAt(0).toUpperCase()}
                        </div>
                      {/each}
                    </div>
                    <div class="text-sm text-gray-700">
                      <span class="font-medium">
                        {getTotalQuantityFromOthers(product.id)} in group cart
                      </span>
                      <div class="text-xs text-gray-500 mt-0.5">
                        (from others)
                      </div>
                    </div>
                  </div>
                {:else}
                  <!-- Invisible placeholder to maintain spacing -->
                  <div
                    class="flex items-center gap-3 bg-transparent px-4 py-3 rounded-lg border border-transparent"
                  >
                    <div class="text-sm text-transparent">
                      <span class="font-medium">0 in group cart</span>
                      <div class="text-xs mt-0.5">(from others)</div>
                    </div>
                  </div>
                {/if}
              </div>

              <!-- Group Buy Option -->
              <div class="">
                {#if quantities[product.id] > 0 && !product.offer}
                  <div
                    class="flex items-center gap-3 bg-blue-50 px-4 py-3 rounded-lg border border-blue-100"
                  >
                    <input
                      type="checkbox"
                      id="share-{product.id}"
                      checked={!!findItem(product.id)?.can_share}
                      on:change={() => toggleCanShare(product)}
                      class="h-4 w-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                    />
                    <label
                      for="share-{product.id}"
                      class="text-sm font-medium text-blue-700 cursor-pointer"
                    >
                      Opt For Group Buy
                    </label>
                  </div>
                {:else}
                  <!-- Invisible placeholder to maintain spacing -->
                  <div
                    class="flex items-center gap-3 bg-transparent px-4 py-3 rounded-lg border border-transparent"
                  >
                    <div class="h-4 w-4"></div>
                    <div class="text-sm font-medium text-transparent">
                      Opt For Group Buy
                    </div>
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
                return total + (product ? product.unit_price * qty : 0);
              }, 0)
              .toFixed(2)}
          </div>
        </div>
      {/if}
    </div>
  </div>
  {#if $sidebarIsVisible}
    <div
      class="w-96 shrink-0 border-l border-gray-200 bg-white h-screen overflow-y-auto sticky top-0"
    >
      <GrocerySidebar
        {userBasketItems}
        {otherUserItems}
        {otherParticipants}
        {cartItems}
        {basketInfo}
        {sharedCartInfo}
        {suggestionsBreakdown}
      />
    </div>
  {/if}
</div>
