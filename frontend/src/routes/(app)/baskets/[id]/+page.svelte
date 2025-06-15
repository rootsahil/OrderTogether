<script>
    import { page } from '$app/stores'; // Correct import for URL parameters
    import { onMount } from 'svelte';
    import { auth, DJANGO_API_URL } from '$lib/authStore.js'; // For auth state and CSRF token

    // --- State for the Page ---
    let basketId = $page.params.id; // Get the specific basket ID from the URL
    let itemsInBasket = []; // Will hold items fetched from the backend
    let availableProducts = []; // Will hold all products fetched from the backend
    let isLoading = true;
    let error = null;

    // --- Data Fetching on Page Load ---
    onMount(async () => {
        // When the page loads, fetch both the current basket's items and all available products
        await Promise.all([
            fetchItemsInBasket(),
            fetchAvailableProducts()
        ]);
        isLoading = false;
    });

    async function fetchItemsInBasket() {
        try {
            // This URL fetches the items for this specific basket
            const response = await fetch(`${DJANGO_API_URL}/api/baskets/${basketId}/items/`, { credentials: 'include' });
            if (!response.ok) {
                // If the user doesn't have permission, Django will give a 403 Forbidden
                if (response.status === 403) throw new Error('You do not have permission to view this basket.');
                throw new Error('Failed to load your basket items.');
            }
            itemsInBasket = await response.json();
        } catch (err) {
            error = err.message;
            console.error("Error fetching basket items:", err);
        }
    }

    async function fetchAvailableProducts() {
        try {
            // This URL fetches all available products to display on the left
            const response = await fetch(`${DJANGO_API_URL}/api/products/`, { credentials: 'include' });
            if (!response.ok) throw new Error('Failed to load product list.');
            availableProducts = await response.json();
        } catch (err) {
            // It's okay if products don't load, we can still manage the basket
            console.error("Error fetching available products:", err);
        }
    }

    // --- Basket Modification Functions ---

    async function addItemToBasket(productToAdd) {
        // When a user clicks '+', first check if the item is already in the basket
        const existingItem = itemsInBasket.find(item => item.product.id === productToAdd.id);

        if (existingItem) {
            // If it exists, just increase its quantity by 1
            await updateItemQuantity(existingItem, existingItem.quantity + 1);
        } else {
            // If it's a new item, create a new BasketItem entry in the database
            let csrfToken;
            auth.subscribe(value => { csrfToken = value.csrfToken; })(); // Get security token

            try {
                // POST to the list endpoint to create a new item
                const response = await fetch(`${DJANGO_API_URL}/api/basket-items/`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
                    credentials: 'include',
                    body: JSON.stringify({
                        basket: basketId,      // The ID of the basket we're adding to
                        product: productToAdd.id, // The ID of the product being added
                        quantity: 1,
                    })
                });

                if (!response.ok) throw new Error('Failed to add item.');
                
                // For a great user experience, refetch the basket to show the newly added item
                await fetchItemsInBasket(); 
            } catch (err) {
                error = err.message; // Display error on the page
                console.error(err);
            }
        }
    }

    async function updateItemQuantity(itemToUpdate, newQuantity) {
        if (newQuantity <= 0) {
            // If quantity becomes 0, just remove the item from the basket
            await removeItemFromBasket(itemToUpdate);
            return;
        }

        let csrfToken;
        auth.subscribe(value => { csrfToken = value.csrfToken; })();

        try {
            // PATCH to the specific item's URL to update its quantity
            const response = await fetch(`${DJANGO_API_URL}/api/basket-items/${itemToUpdate.id}/`, {
                method: 'PATCH',
                headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
                credentials: 'include',
                body: JSON.stringify({ quantity: newQuantity })
            });
            if (!response.ok) throw new Error('Failed to update quantity.');

            // Update our local list for an instant UI change
            const updatedItem = await response.json();
            itemsInBasket = itemsInBasket.map(item => 
                item.id === updatedItem.id ? { ...item, quantity: updatedItem.quantity } : item
            );
        } catch (err) {
            error = err.message;
            console.error(err);
        }
    }

    async function removeItemFromBasket(itemToRemove) {
        let csrfToken;
        auth.subscribe(value => { csrfToken = value.csrfToken; })();

        try {
            // DELETE request to the specific item's URL
            const response = await fetch(`${DJANGO_API_URL}/api/basket-items/${itemToRemove.id}/`, {
                method: 'DELETE',
                headers: { 'X-CSRFToken': csrfToken },
                credentials: 'include',
            });
            // A successful DELETE often returns status 204 No Content
            if (!response.ok && response.status !== 204) {
                throw new Error('Failed to remove item.');
            }

            // Update our local list for an instant UI change
            itemsInBasket = itemsInBasket.filter(item => item.id !== itemToRemove.id);
        } catch (err) {
            error = err.message;
            console.error(err);
        }
    }

    // Add this function inside the <script> of src/routes/baskets/[id]/+page.svelte

    async function toggleItemSharing(itemToUpdate) {
        // Get the CSRF token for the secure request
        let csrfToken;
        auth.subscribe(value => { csrfToken = value.csrfToken; })();

        // Note: Because we use `bind:checked` on the checkbox, the `itemToUpdate.can_share`
        // value in our local `itemsInBasket` array is ALREADY updated when this function runs.
        // We are just telling the backend to sync up with this new state.
        
        try {
            const response = await fetch(`${DJANGO_API_URL}/api/basket-items/${itemToUpdate.id}/`, {
                method: 'PATCH', // PATCH is ideal for updating just one field
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                },
                credentials: 'include',
                body: JSON.stringify({ can_share: itemToUpdate.can_share }) // Send the new state
            });

            if (!response.ok) {
                // If the API call fails, revert the checkbox in the UI for a better user experience
                itemToUpdate.can_share = !itemToUpdate.can_share;
                // Force Svelte to recognize the array has changed
                itemsInBasket = [...itemsInBasket]; 
                throw new Error('Failed to update sharing preference.');
            }
            
            // No need to refetch data, we've already updated the local state optimistically!
            console.log(`Item '${itemToUpdate.product.base_name}' can_share set to ${itemToUpdate.can_share}`);

        } catch (err) {
            error = err.message;
            console.error(err);
        }
    }

    // Reactive calculated total for the basket
    $: totalCost = itemsInBasket.reduce((sum, item) => sum + (parseFloat(item.unit_price) * item.quantity), 0);
</script>

<svelte:head>
    <title>Basket Details</title>
</svelte:head>

<div class="page-container">
    <a href="/baskets" class="back-link">&larr; Back to All Baskets</a>
    <h1>Basket Details</h1>

    {#if isLoading}
        <p>Loading basket...</p>
    {:else if error}
        <p class="error-message">Error: {error}</p>
    {:else}
        <div class="basket-layout">
            <div class="panel product-list-panel">
                <h2>Add Items to Basket</h2>
                <input type="search" placeholder="Search for products..." class="search-input" />
                <ul class="product-list">
                    {#each availableProducts as product (product.id)}
                        <li class="product-item">
                            <div class="product-info">
                                <span class="product-name">{product.base_name}</span>
                                <span class="product-unit">({product.unit_quantity} {product.unit_label})</span>
                            </div>
                            <div class="product-actions">
                                <span class="product-price">${parseFloat(product.base_price).toFixed(2)}</span>
                                <button on:click={() => addItemToBasket(product)} class="add-button" title="Add to basket">+</button>
                            </div>
                        </li>
                    {/each}
                </ul>
            </div>

            <div class="panel items-in-basket-panel">
                <h2>Items in Your Basket</h2>
                <ul class="basket-item-list">
                    {#each itemsInBasket as item (item.id)}
                        <li class="basket-item">
                            <div class="basket-item-details">
                                <span class="item-name">{item.product.base_name}</span>
                                <span class="item-unit-price">(${parseFloat(item.unit_price).toFixed(2)} / each)</span>
                            </div>

                            <div class="basket-item-controls">
                                <button on:click={() => updateItemQuantity(item, item.quantity - 1)} class="quantity-btn" title="Decrease quantity">-</button>
                                <span class="quantity-display">{item.quantity}</span>
                                <button on:click={() => updateItemQuantity(item, item.quantity + 1)} class="quantity-btn" title="Increase quantity">+</button>
                            </div>

                            <div class="share-toggle-container">
                                <label class="switch" title={item.can_share ? 'Mark as NOT shareable' : 'Mark as shareable for group buys'}>
                                    <input
                                        type="checkbox"
                                        bind:checked={item.can_share}
                                        on:change={() => toggleItemSharing(item)}
                                    />
                                    <span class="slider"></span>
                                </label>
                                <span class="share-label" class:sharing={item.can_share}>
                                    {item.can_share ? 'Sharing' : 'Solo'}
                                </span>
                            </div>
                            <span class="line-total">${(parseFloat(item.unit_price) * item.quantity).toFixed(2)}</span>
                            <button on:click={() => removeItemFromBasket(item)} class="remove-btn" title="Remove item">🗑️</button>
                        </li>
                    {:else}
                        <p class="empty-basket-message">Your basket is empty. Add items from the list on the left!</p>
                    {/each}
                </ul>
                <div class="basket-total">
                    <span>Total:</span>
                    <span>${totalCost.toFixed(2)}</span>
                </div>
            </div>
        </div>
    {/if}
</div>

<style>
    .page-container { max-width: 1200px; margin: 2rem auto; padding: 0 1rem; }
    .back-link { display: inline-block; margin-bottom: 1rem; color: #10B981; text-decoration: none; font-weight: 500; }
    .back-link:hover { text-decoration: underline; }
    h1 { font-size: 2rem; font-weight: bold; margin-bottom: 1.5rem; }
    h2 { font-size: 1.25rem; font-weight: 600; margin-bottom: 1rem; border-bottom: 1px solid #e2e8f0; padding-bottom: 0.5rem; }
    .basket-layout { display: grid; grid-template-columns: 1fr 2fr; gap: 2rem; }
    @media (max-width: 768px) { .basket-layout { grid-template-columns: 1fr; } }
    .panel { background-color: #f9fafb; border: 1px solid #e5e7eb; border-radius: 8px; padding: 1.5rem; }
    .search-input { width: 100%; padding: 0.5rem; border-radius: 4px; border: 1px solid #d1d5db; margin-bottom: 1rem; }

    /* Product List (Left Panel) */
    .product-list { list-style: none; padding: 0; }
    .product-item { display: flex; justify-content: space-between; align-items: center; padding: 0.75rem 0.25rem; border-bottom: 1px solid #e5e7eb; }
    .product-item:last-child { border-bottom: none; }
    .product-info { display: flex; flex-direction: column; }
    .product-name { font-weight: 500; }
    .product-unit { font-size: 0.8rem; color: #6b7280; }
    .product-actions { display: flex; align-items: center; gap: 0.75rem; }
    .product-price { font-weight: 500; font-size: 0.9rem; }
    .add-button { background-color: #10B981; color: white; border: none; border-radius: 50%; width: 2rem; height: 2rem; font-size: 1.5rem; line-height: 1; cursor: pointer; transition: background-color 0.2s; }
    .add-button:hover { background-color: #059669; }

    /* Basket List (Right Panel) */
    .basket-item-list { list-style: none; padding: 0; }
    .basket-item { display: grid; grid-template-columns: minmax(0, 1fr) auto auto auto; align-items: center; gap: 1rem; padding: 0.75rem 0.25rem; border-bottom: 1px solid #e5e7eb; }
    .basket-item:last-child { border-bottom: none; }
    .basket-item-details { display: flex; flex-direction: column; overflow: hidden; }
    .item-name { font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .item-unit-price { font-size: 0.8rem; color: #6b7280; }
    .basket-item-controls { display: flex; align-items: center; justify-content: center; gap: 0.75rem; }
    .quantity-btn { background-color: #e5e7eb; color: #374151; border: none; border-radius: 50%; width: 1.75rem; height: 1.75rem; font-weight: bold; cursor: pointer; display: flex; align-items: center; justify-content: center; }
    .quantity-display { font-weight: 500; min-width: 1.5rem; text-align: center; }
    .line-total { font-weight: 600; text-align: right; min-width: 70px; }
    .remove-btn { background: none; border: none; color: #ef4444; cursor: pointer; font-size: 1.25rem; padding: 0.25rem; }
    .remove-btn:hover { color: #dc2626; }
    .empty-basket-message { text-align: center; color: #6b7280; padding: 2rem 0; }
    .basket-total { display: flex; justify-content: space-between; font-size: 1.25rem; font-weight: bold; padding-top: 1rem; margin-top: 1rem; border-top: 2px solid #e5e7eb; }

    .error-message { color: #D8000C; background-color: #FFD2D2; border: 1px solid #D8000C; padding: 1rem; border-radius: 8px; text-align: center; }

    /* Add these new styles to the <style> block of src/routes/baskets/[id]/+page.svelte */

    /* Update the basket item grid to have 5 columns */
    .basket-item {
        display: grid;
        /* Update this line */
        grid-template-columns: minmax(0, 1fr) auto auto auto auto;
        align-items: center;
        gap: 1rem;
        padding: 0.75rem 0.25rem;
        border-bottom: 1px solid #e5e7eb;
    }

    /* Styles for the new share toggle container */
    .share-toggle-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 0.25rem;
    }

    .share-label {
        font-size: 0.7rem;
        font-weight: 500;
        color: #6b7280; /* Gray for 'Solo' */
        text-transform: uppercase;
        letter-spacing: 0.05em;
        transition: color 0.2s ease-in-out;
    }
    .share-label.sharing {
        color: #059669; /* Green for 'Sharing' */
    }


    /* The switch - a checkbox disguised as a toggle */
    .switch {
        position: relative;
        display: inline-block;
        width: 34px;
        height: 20px;
    }
    .switch input {
        opacity: 0;
        width: 0;
        height: 0;
    }
    .slider {
        position: absolute;
        cursor: pointer;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background-color: #ccc;
        transition: .4s;
        border-radius: 34px;
    }
    .slider:before {
        position: absolute;
        content: "";
        height: 12px;
        width: 12px;
        left: 4px;
        bottom: 4px;
        background-color: white;
        transition: .4s;
        border-radius: 50%;
    }
    input:checked + .slider {
        background-color: #10B981; /* Your primary green */
    }
    input:focus + .slider {
        box-shadow: 0 0 1px #10B981;
    }
    input:checked + .slider:before {
        transform: translateX(14px);
    }    

</style>