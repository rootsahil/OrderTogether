<script>
    import { goto } from "$app/navigation";
    import { auth, loginUser } from "$lib/authStore.js";
    import { onMount } from "svelte";
    import { loginRole } from "$lib/stores.js";

    export let data;

    // State for the UI theme toggle.
    let selectedRole = "STUDENT";

    let username = "";
    let password = "";
    let errorMessage = "";
    let isLoading = false;

    async function handleSubmit() {
        isLoading = true;
        errorMessage = "";
        const result = await loginUser(username, password); // Logic is the same regardless of theme
        if (result.success) {
            // Redirect after successful login
            goto("/dashboard");
        } else {
            // Handle error
            errorMessage = result.error;
        }
        isLoading = false;
    }

    // Redirect if already logged in
    onMount(() => {
        if (data.isAuthenticated) {
            goto("/dashboard");
        }
    });
</script>

<svelte:head>
    <title>Login | Together</title>
</svelte:head>

<div
    class="login-page-container {selectedRole === 'STUDENT'
        ? 'chef-theme'
        : 'admin-theme'}"
>
    <div class="login-form-card">
        <div class="role-toggle">
            <button
                class="role-button"
                class:active={selectedRole === "STUDENT"}
                on:click={() => {
                    selectedRole = "STUDENT";
                    loginRole.set("STUDENT");
                }}
            >
                <span class="role-icon">🧑‍🍳</span> Kitchen Member
            </button>
            <button
                class="role-button"
                class:active={selectedRole === "KITCHEN_ADMIN"}
                on:click={() => {
                    selectedRole = "KITCHEN_ADMIN";
                    loginRole.set("KITCHEN_ADMIN");
                }}
            >
                <span class="role-icon">👑</span> Kitchen Admin
            </button>
        </div>

        <h1>Welcome Back!</h1>

        {#if errorMessage}
            <p class="error-message">{errorMessage}</p>
        {/if}

        <form on:submit|preventDefault={handleSubmit}>
            <div class="form-group">
                <label for="username">Username</label>
                <input
                    type="text"
                    id="username"
                    bind:value={username}
                    required
                    disabled={isLoading}
                    autocomplete="username"
                />
            </div>
            <div class="form-group">
                <label for="password">Password</label>
                <input
                    type="password"
                    id="password"
                    bind:value={password}
                    required
                    disabled={isLoading}
                />
            </div>
            <button type="submit" class="btn-login" disabled={isLoading}>
                {#if isLoading}Logging in...{:else}Login{/if}
            </button>
        </form>

        <p class="extra-links">
            Don't have an account? <a href="/register">Sign Up</a>
        </p>
    </div>
</div>

<style>
    /* Base styles */
    h1 {
        margin-top: 0;
        margin-bottom: 1.5rem;
        color: #333;
    }
    .login-page-container {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 80vh;
    }
    .login-form-card {
        background-color: #fff;
        padding: 2rem 2.5rem;
        border-radius: 12px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
        width: 100%;
        max-width: 450px;
        text-align: center;
    }

    /* Role Toggle Styles */
    .role-toggle {
        display: flex;
        background-color: #f0f0f0;
        border-radius: 8px;
        padding: 4px;
        margin-bottom: 1.5rem;
        width: 100%; /* Make toggle fill the card width */
    }
    .role-button {
        flex: 1 1 0;
        padding: 0.75rem 0;
        border: none;
        background-color: transparent;
        border-radius: 6px;
        font-weight: 600;
        font-size: 1rem;
        cursor: pointer;
        transition: all 0.3s ease;
        color: #555;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
        white-space: normal;
    }
    .role-icon {
        font-size: 1.2rem;
    }

    /* Form Styles */
    .form-group {
        margin-bottom: 1.25rem;
        text-align: left;
    }
    .form-group label {
        display: block;
        margin-bottom: 0.5rem;
        font-weight: 500;
        color: #555;
    }
    .form-group input {
        width: 100%;
        padding: 0.75rem;
        border: 1px solid #ddd;
        border-radius: 4px;
        box-sizing: border-box;
        font-size: 1rem;
    }
    .btn-login {
        display: block;
        width: 100%;
        padding: 0.85rem;
        color: white;
        border: none;
        border-radius: 4px;
        font-size: 1rem;
        font-weight: bold;
        cursor: pointer;
        transition: background-color 0.3s ease;
    }
    .btn-login:disabled {
        background-color: #cccccc;
        cursor: not-allowed;
    }
    .error-message {
        color: #d8000c;
        background-color: #ffd2d2;
        padding: 0.75rem;
        border-radius: 4px;
        margin-top: 1rem;
        text-align: center;
    }
    .extra-links {
        text-align: center;
        margin-top: 1.5rem;
        font-size: 0.9rem;
    }
    .extra-links a {
        color: #10b981;
        text-decoration: none;
    }

    /* --- THEME STYLES --- */

    /* "Kitchen Member" (Chef) Theme */
    .login-page-container.chef-theme {
        background-color: #f0fdf4; /* Light green background */
    }
    .login-page-container.chef-theme .role-button.active {
        background-color: #10b981;
        color: white;
        box-shadow: 0 2px 4px rgba(16, 185, 129, 0.2);
    }
    .login-page-container.chef-theme .btn-login {
        background-color: #10b981;
    }
    .login-page-container.chef-theme .btn-login:hover {
        background-color: #0d9269;
    }
    .login-page-container.chef-theme .form-group input:focus {
        border-color: #10b981;
        outline: none;
        box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.2);
    }

    /* Kitchen Admin Theme */
    .login-page-container.admin-theme {
        background-color: #eff6ff; /* Light blue background */
    }
    .login-page-container.admin-theme .role-button.active {
        background-color: #3b82f6;
        color: white;
        box-shadow: 0 2px 4px rgba(59, 130, 246, 0.2);
    }
    .login-page-container.admin-theme .btn-login {
        background-color: #3b82f6;
    }
    .login-page-container.admin-theme .btn-login:hover {
        background-color: #2563eb;
    }
    .login-page-container.admin-theme .form-group input:focus {
        border-color: #3b82f6;
        outline: none;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2);
    }
</style>
