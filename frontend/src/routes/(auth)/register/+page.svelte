<script>
    import { goto } from "$app/navigation";
    import { registerUser } from "$lib/authStore.js";
    import { onMount } from "svelte";

    export let data;

    // --- State Management ---
    let selectedRole = ""; // Will be 'KITCHEN_ADMIN' or 'STUDENT'

    let username = "";
    let email = "";
    let password = "";
    let password2 = "";

    let errorMessage = "";
    let isLoading = false;

    // --- Functions ---
    function selectRole(role) {
        selectedRole = role;
    }

    async function handleSubmit() {
        isLoading = true;
        errorMessage = "";

        if (password !== password2) {
            errorMessage = "Passwords do not match.";
            isLoading = false;
            return;
        }

        const result = await registerUser(
            username,
            email,
            password,
            password2,
            selectedRole,
        );

        if (result.success) {
            // Redirect after successful login
            goto("/dashboard");
        } else {
            // Handle error
            errorMessage = result.error || "An unknown error occurred.";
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
    <title>Register | Together</title>
</svelte:head>

<div class="page-container">
    {#if !selectedRole}
        <div class="card">
            <h1>Join as a...</h1>
            <p>
                First, let us know who you are. This will help us set up your
                experience.
            </p>
            <div class="role-options">
                <button
                    class="role-option"
                    on:click={() => selectRole("KITCHEN_ADMIN")}
                >
                    <span class="role-icon">👑</span>
                    <span class="role-title">Kitchen Admin</span>
                    <span class="role-description"
                        >I'm setting up a new Kitchen for my flatmates to use.</span
                    >
                </button>
                <button
                    class="role-option"
                    on:click={() => selectRole("STUDENT")}
                >
                    <span class="role-icon">🧑‍🍳</span>
                    <span class="role-title">Kitchen Member (Chef)</span>
                    <span class="role-description"
                        >I'm joining a Kitchen that my flatmate has already set
                        up.</span
                    >
                </button>
            </div>
        </div>
    {:else}
        <div class="card">
            <button class="back-to-roles" on:click={() => (selectedRole = "")}
                >&larr; Change Role</button
            >

            <h1>
                Create Your {selectedRole === "KITCHEN_ADMIN"
                    ? "Admin"
                    : "Chef"} Account
            </h1>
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
                    <label for="email">Email</label>
                    <input
                        type="email"
                        id="email"
                        bind:value={email}
                        required
                        disabled={isLoading}
                        autocomplete="email"
                    />
                </div>
                <div class="form-group">
                    <label for="password">Password (min. 8 characters)</label>
                    <input
                        type="password"
                        id="password"
                        bind:value={password}
                        required
                        minlength="8"
                        disabled={isLoading}
                    />
                </div>
                <div class="form-group">
                    <label for="password2">Confirm Password</label>
                    <input
                        type="password"
                        id="password2"
                        bind:value={password2}
                        required
                        minlength="8"
                        disabled={isLoading}
                    />
                </div>
                <button
                    type="submit"
                    class="btn btn-primary"
                    disabled={isLoading}
                >
                    {#if isLoading}Registering...{:else}Create Account{/if}
                </button>
            </form>
            {#if errorMessage}
                <p class="error-message">{errorMessage}</p>
            {/if}
            <p class="extra-links">
                Already have an account? <a href="/login">Login</a>
            </p>
        </div>
    {/if}
</div>

<style>
    .page-container {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 80vh;
        padding: 2rem;
    }
    .card {
        background-color: #fff;
        padding: 2rem 2.5rem;
        border-radius: 12px;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.08);
        width: 100%;
        max-width: 500px;
    }
    h1 {
        text-align: center;
        margin-top: 0;
        margin-bottom: 0.5rem;
    }
    .card > p {
        text-align: center;
        color: #555;
        margin-bottom: 2rem;
    }
    .role-options {
        display: flex;
        flex-direction: column;
        gap: 1rem;
    }
    .role-option {
        background-color: #f9fafb;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 1.5rem;
        text-align: left;
        cursor: pointer;
        transition: all 0.2s ease;
        width: 100%;
    }
    .role-option:hover {
        border-color: #10b981;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.05);
    }
    .role-icon {
        font-size: 2rem;
        display: block;
        margin-bottom: 0.5rem;
    }
    .role-title {
        font-size: 1.2rem;
        font-weight: 600;
        display: block;
    }
    .role-description {
        color: #6b7280;
    }
    .back-to-roles {
        background: none;
        border: none;
        color: #10b981;
        font-weight: 500;
        cursor: pointer;
        margin-bottom: 1.5rem;
        padding: 0;
    }
    .form-group {
        margin-bottom: 1.25rem;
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
    .btn-primary {
        display: block;
        width: 100%;
        padding: 0.85rem;
        background-color: #10b981;
        color: white;
        border: none;
        border-radius: 4px;
        font-size: 1rem;
        font-weight: bold;
        cursor: pointer;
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
</style>
