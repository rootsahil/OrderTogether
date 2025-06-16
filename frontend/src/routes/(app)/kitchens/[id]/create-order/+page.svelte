<script>
    import { goto } from '$app/navigation';
    import { auth } from '$lib/authStore.js';
    import { baseURL } from '$lib/constants';
    import { page } from '$app/stores';

    // Get the kitchen ID from the URL
    const kitchenId = $page.params.id;

    let deliveryAt = '';
    let errorMessage = '';
    let isLoading = false;

    async function handleStartOrder() {
        if (!deliveryAt) {
            errorMessage = 'Please select a delivery date and time.';
            return;
        }
        isLoading = true;
        errorMessage = '';
        const csrfToken = $auth.csrfToken;

        try {
            const response = await fetch(`${baseURL}/api/kitchens/${kitchenId}/create-order/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
                credentials: 'include',
                body: JSON.stringify({ delivery_at: deliveryAt }),
            });

            const responseData = await response.json();
            if (!response.ok) {
                throw new Error(responseData.detail || 'Failed to start the order.');
            }

            // Success! Navigate back to the kitchen hub.
            alert('New order has been started! Members can now add items.');
            goto(`/kitchens/${kitchenId}`);

        } catch (err) {
            errorMessage = err.message;
        }
        isLoading = false;
    }
</script>

<svelte:head>
    <title>Start a New Order</title>
</svelte:head>

<div class="page-container">
    <div class="form-card">
        <h1>Start a New Group Order</h1>
        <p>Select a future delivery date. Your kitchen members will be able to add items until 2 PM the day before delivery.</p>

        <form on:submit|preventDefault={handleStartOrder} class="create-form">
            <label for="delivery-date">Select Delivery Date & Time</label>
            <input type="datetime-local" id="delivery-date" bind:value={deliveryAt} required disabled={isLoading} />
            
            <button type="submit" class="btn btn-primary" disabled={isLoading}>
                {#if isLoading}Starting Order...{:else}Start New Order{/if}
            </button>
        </form>

        {#if errorMessage}
            <p class="error-message">{errorMessage}</p>
        {/if}

        <div class="back-action">
            <a href="/kitchens/{kitchenId}">&larr; Back to Kitchen Hub</a>
        </div>
    </div>
</div>

<style>
    .page-container { display: flex; justify-content: center; align-items: center; min-height: 80vh; padding: 2rem; background-color: #f8fafc;}
    .form-card { background: white; padding: 2.5rem; border-radius: 12px; box-shadow: 0 5px 15px rgba(0,0,0,0.08); width: 100%; max-width: 500px; }
    h1 { margin-top: 0; font-size: 1.75rem; text-align: center; }
    p { color: #555; margin-bottom: 2rem; text-align: center; }
    .create-form { display: flex; flex-direction: column; gap: 1rem; }
    label { font-weight: 500; text-align: left; }
    input { padding: 0.75rem; font-size: 1rem; border: 1px solid #ccc; border-radius: 8px; }
    .btn-primary { background-color: #10B981; color: white; border: none; padding: 0.8rem; cursor: pointer; }
    .error-message { color: red; text-align: center; margin-top: 1rem; }
    .back-action { text-align: center; margin-top: 1.5rem; }
    a { color: #10B981; text-decoration: none; }
</style>