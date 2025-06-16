<script>
    import { goto } from "$app/navigation";
    import { auth } from "$lib/authStore.js";
    import { baseURL } from "$lib/constants";
    import { onMount } from "svelte";

    let newKitchenName = "";
    let errorMessage = "";
    let isLoading = false;

    // Protect this page: if the user isn't a logged-in admin, send them away.
    onMount(() => {
        if (!$auth.isLoading && $auth.user?.role !== "ADMIN") {
            alert("You don't have permission to view this page.");
            goto("/"); // Redirect to home
        }
    });

    async function handleCreateKitchen() {
        if (!newKitchenName.trim()) {
            errorMessage = "Please enter a name for the kitchen.";
            return;
        }
        isLoading = true;
        errorMessage = "";

        // Always fetch a fresh CSRF token before making a sensitive request
        let csrfToken;
        try {
            const csrfResponse = await fetch(
                `${baseURL}/api/auth/get-csrf-token`,
                {
                    method: "GET",
                    credentials: "include",
                },
            );
            if (!csrfResponse.ok) {
                throw new Error("Failed to fetch CSRF token.");
            }
            const data = await csrfResponse.json();
            csrfToken = data.csrfToken;
            if (!csrfToken) {
                throw new Error("Missing security token. Please refresh.");
            }
        } catch (err) {
            errorMessage = err.message;
            isLoading = false;
            return;
        }

        try {
            const response = await fetch(`${baseURL}/api/kitchens/create/`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken,
                },
                credentials: "include",
                body: JSON.stringify({ name: newKitchenName }),
            });

            const responseData = await response.json();
            if (!response.ok) {
                throw new Error(
                    responseData.detail ||
                        responseData.error ||
                        "Failed to create kitchen.",
                );
            }

            goto("/");
        } catch (err) {
            errorMessage = err.message;
            console.error("Create kitchen error:", err);
        }
        isLoading = false;
    }
</script>

<svelte:head>
    <title>Create a New Kitchen</title>
</svelte:head>

<div class="page-container">
    <div class="form-card">
        <h1>Create a New Kitchen</h1>
        <p>Give your new kitchen a name so your flatmates can find it.</p>

        <form
            on:submit|preventDefault={handleCreateKitchen}
            class="create-form"
        >
            <input
                type="text"
                bind:value={newKitchenName}
                placeholder="e.g., Beit Hall Floor 2"
                required
                disabled={isLoading}
            />
            <button type="submit" class="btn btn-primary" disabled={isLoading}>
                {#if isLoading}Creating...{:else}Create Kitchen{/if}
            </button>
        </form>

        {#if errorMessage}
            <p class="error-message">{errorMessage}</p>
        {/if}

        <div class="back-action">
            <a href="/dashboard">&larr; Back to Dashboard</a>
        </div>
    </div>
</div>

<style>
    .page-container {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 80vh;
        padding: 2rem;
        background-color: #f8fafc;
    }
    .form-card {
        background: white;
        padding: 2rem 2.5rem;
        border-radius: 12px;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.08);
        width: 100%;
        max-width: 500px;
    }
    h1 {
        margin-top: 0;
        font-size: 1.75rem;
        text-align: center;
    }
    p {
        color: #555;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    .create-form {
        display: flex;
        flex-direction: column;
        gap: 1rem;
    }
    .create-form input {
        padding: 0.75rem;
        font-size: 1rem;
        border: 1px solid #ccc;
        border-radius: 8px;
    }
    .btn {
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        cursor: pointer;
        border: none;
    }
    .btn-primary {
        background-color: #10b981;
        color: white;
    }
    .error-message {
        color: red;
        text-align: center;
        margin-top: 1rem;
    }
    .back-action {
        text-align: center;
        margin-top: 1.5rem;
    }
    .back-action a {
        color: #10b981;
        text-decoration: none;
        font-weight: 500;
    }
</style>
