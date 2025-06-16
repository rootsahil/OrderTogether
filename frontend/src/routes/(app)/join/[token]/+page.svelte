<script>
    import { auth } from "$lib/authStore.js";
    import { baseURL } from "$lib/constants";
    import { page } from "$app/stores";
    import { goto } from "$app/navigation";
    import { onMount } from "svelte";
    import SuccessModal from "$lib/components/SuccessModal.svelte";

    export let data;
    // The 'invite' object (containing kitchen details) comes from our +page.js
    const { invite } = data;

    let isLoading = false;
    let errorMessage = "";
    let showSuccess = false;

    // If the user is logged out, we can store the token to use after login
    onMount(() => {
        if (!$auth.isAuthenticated) {
            sessionStorage.setItem("invite_token", $page.params.token);
        }
    });

    async function acceptInvitation() {
        isLoading = true;
        errorMessage = "";
        const inviteToken = $page.params.token;
        const csrfToken = $auth.csrfToken;

        try {
            const response = await fetch(
                `${baseURL}/api/kitchens/invites/${inviteToken}/accept/`,
                {
                    method: "POST",
                    headers: { "X-CSRFToken": csrfToken },
                    credentials: "include",
                },
            );
            const responseData = await response.json();
            if (!response.ok)
                throw new Error(
                    responseData.error || "Failed to join kitchen.",
                );

            // Success!
            showSuccess = true;
        } catch (err) {
            errorMessage = err.message;
        }
        isLoading = false;
    }
</script>

<svelte:head>
    <title>Join Kitchen - Together</title>
</svelte:head>

<div class="page-container">
    <div class="card">
        <span class="icon">🎉</span>
        <h2>You're Invited!</h2>
        <p>
            Your kitchen admin, <strong>{invite.kitchen.admin.username}</strong
            >, has invited you to join:
        </p>
        <p class="kitchen-name">{invite.kitchen.name}</p>
        <hr />

        {#if $auth.isAuthenticated}
            <p>Welcome back, {$auth.user.username}! Click below to accept.</p>
            <button
                class="btn btn-primary"
                on:click={acceptInvitation}
                disabled={isLoading}
            >
                {#if isLoading}Joining...{:else}Accept Invitation{/if}
            </button>
        {:else}
            <p>Please log in or create an account to join the kitchen.</p>
            <div class="auth-buttons">
                <a href="/login" class="btn btn-primary">Login</a>
                <a href="/register" class="btn btn-secondary">Register</a>
            </div>
        {/if}

        {#if errorMessage}
            <p class="error-message">{errorMessage}</p>
        {/if}

        {#if showSuccess}
            <SuccessModal
                title="Welcome to the kitchen 🥳"
                message="You’re now part of {invite.kitchen
                    .name}. Let’s get cooking!"
                on:close={() => goto("/dashboard", { invalidateAll: true })}
                showButton={true}
            />
        {/if}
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
    .card {
        background: white;
        padding: 2.5rem;
        border-radius: 16px;
        text-align: center;
        max-width: 480px;
        width: 100%;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.1);
    }
    .icon {
        font-size: 3rem;
    }
    h2 {
        margin: 1rem 0 0.5rem;
        font-size: 1.75rem;
    }
    p {
        color: #4a5568;
        line-height: 1.6;
    }
    hr {
        border: none;
        border-top: 1px solid #e5e7eb;
        margin: 1.5rem 0;
    }
    .kitchen-name {
        font-size: 1.5rem;
        font-weight: bold;
        color: #333;
    }
    .auth-buttons {
        display: flex;
        gap: 1rem;
        justify-content: center;
        margin-top: 1rem;
    }
    .btn {
        display: inline-block;
        padding: 0.8rem 1.75rem;
        border-radius: 8px;
        font-weight: 600;
        text-decoration: none;
        border: none;
        cursor: pointer;
    }
    .btn-primary {
        background-color: #10b981;
        color: white;
    }
    .btn-secondary {
        background-color: #e5e7eb;
        color: #1f2937;
    }
    .error-message {
        color: #dc2626;
        margin-top: 1rem;
        font-weight: 500;
    }
</style>
