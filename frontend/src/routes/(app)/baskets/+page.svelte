<script>
    import { onMount } from 'svelte';
    import { auth } from '$lib/authStore.js';
    import { baseURL } from '$lib/constants';
    import { goto } from '$app/navigation';

    let myBaskets = [];
    let isLoading = true;
    let newBasketName = '';
    let errorMessage = '';

    // onMount runs after the component is first added to the page.
    // It's the perfect place to fetch initial data for the page.
    onMount(async () => {
        // If the user isn't authenticated when they land here, send them to login.
        if (!$auth.isAuthenticated) {
            goto('/login');
            return;
        }
        await fetchMyBaskets();
    });

    async function fetchMyBaskets() {
        isLoading = true;
        try {
            const response = await fetch(`${baseURL}/api/my-personal-baskets/`, {
                credentials: 'include', // Important to send the session cookie!
            });
            if (!response.ok) {
                throw new Error('Failed to fetch your baskets.');
            }
            myBaskets = await response.json();
        } catch (error) {
            console.error("Fetch baskets error:", error);
            errorMessage = "Could not load your baskets. Please try again later.";
        }
        isLoading = false;
    }

    async function handleCreateBasket() {
        if (!newBasketName.trim()) {
            errorMessage = "Please enter a name for your new basket.";
            return;
        }
        errorMessage = ''; // Clear old errors

        // We need the CSRF token from our auth store for the POST request
        let csrfToken;
        const unsubscribe = auth.subscribe(value => csrfToken = value.csrfToken);
        unsubscribe();

        if (!csrfToken) {
             errorMessage = "Security token missing. Please refresh the page.";
             return;
        }

        try {
            const response = await fetch(`${baseURL}/api/my-personal-baskets/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                },
                credentials: 'include',
                body: JSON.stringify({ name: newBasketName }),
            });

            const createdBasket = await response.json();

            if (!response.ok) {
                // Use the error message from the backend if available
                throw new Error(createdBasket.error || 'Failed to create the basket.');
            }
            
            // Add the newly created basket to the top of our list and clear the input field
            myBaskets = [createdBasket, ...myBaskets];
            newBasketName = '';

        } catch (error) {
            console.error("Create basket error:", error);
            errorMessage = error.message;
        }
    }
</script>

<svelte:head>
    <title>My Personal Baskets</title>
</svelte:head>

<div class="page-container">
    <h1>My Personal Baskets</h1>
    <p>Here you can manage your personal shopping lists before adding them to a group cart, or see your contributions to existing group carts.</p>

    <section class="create-basket-section card-style">
        <h3>Create a New Standalone Basket</h3>
        <form on:submit|preventDefault={handleCreateBasket} class="create-form">
            <input type="text" bind:value={newBasketName} placeholder="e.g., Weekly Groceries, Party Supplies..." aria-label="New basket name" />
            <button type="submit" class="btn btn-primary">Create Basket</button>
        </form>
        {#if errorMessage}
            <p class="error-message">{errorMessage}</p>
        {/if}
    </section>

    <section class="baskets-list-section">
        <h3>Your Baskets</h3>
        {#if isLoading}
            <p>Loading your baskets...</p>
        {:else if myBaskets.length === 0}
            <div class="empty-state">
                <p>You don't have any personal baskets yet. Create one above to get started!</p>
            </div>
        {:else}
            <div class="baskets-list">
                {#each myBaskets as basket (basket.id)}
                    <a href="/baskets/{basket.id}" class="basket-card-link">
                        <div class="basket-card">
                            <span class="basket-name">{basket.name}</span>
                            <span class="basket-status">
                                {#if basket.shared_cart}
                                    (Part of a Group Cart)
                                {:else}
                                    (Standalone)
                                {/if}
                            </span>
                        </div>
                    </a>
                {/each}
            </div>
        {/if}
    </section>
</div>

<style>
    .page-container { max-width: 900px; margin: 2rem auto; padding: 1rem; }
    h1 { margin-bottom: 0.5rem; }
    .page-container > p { margin-bottom: 2rem; color: #555; }
    section { margin-bottom: 2.5rem; }
    .card-style { background-color: #f9f9f9; padding: 1.5rem; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    h3 { margin-top: 0; margin-bottom: 1rem; }
    .create-form { display: flex; gap: 1rem; align-items: center; flex-wrap: wrap; }
    .create-form input { flex-grow: 1; padding: 0.75rem; font-size: 1rem; border: 1px solid #ccc; border-radius: 4px; min-width: 250px; }
    .baskets-list { display: grid; gap: 1rem; }
    .basket-card-link { text-decoration: none; color: inherit; }
    .basket-card { display: flex; justify-content: space-between; align-items: center; padding: 1.5rem; background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); transition: transform 0.2s, box-shadow 0.2s; }
    .basket-card:hover { transform: translateY(-3px); box-shadow: 0 4px 8px rgba(0,0,0,0.08); }
    .basket-name { font-weight: bold; font-size: 1.2rem; color: #2D3748; }
    .basket-status { font-style: italic; color: #666; font-size: 0.9rem; background-color: #eee; padding: 0.25rem 0.5rem; border-radius: 12px; }
    .empty-state { text-align: center; padding: 2rem; background-color: #fafafa; border-radius: 8px; }
    .error-message { color: #D8000C; background-color: #FFD2D2; padding: 0.5rem; border-radius: 4px; margin-top: 1rem; }
    .btn { display: inline-block; padding: 0.75rem 1.5rem; border-radius: 0.5rem; font-size: 1rem; font-weight: 500; cursor: pointer; text-align: center; border: 1px solid transparent; text-decoration: none; }
    .btn-primary { background-color: #10B981; color: white; border-color: #10B981; }
</style>