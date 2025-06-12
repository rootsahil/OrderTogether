<script>
    import { baseURL } from "$lib/constants.js";
    import { auth, logoutUser } from "$lib/authStore.js";
</script>

<header class="app-header">
    <div class="logo">
        <a href="/">OrderTogether</a>
    </div>
    <nav class="main-nav">
        {#if $auth.isAuthenticated}
            <a href="/profile" class="welcome-message">
                Welcome, {$auth.user?.username || "User"}!
            </a>
            {#if $auth.user?.is_staff}
                <a
                    href="${baseURL}/admin"
                    target="_blank"
                    rel="noopener noreferrer">Admin</a
                >
            {/if}
            <button on:click={logoutUser} class="btn-logout">Logout</button>
        {:else}
            <a href="/login" class="nav-link">Login</a>
            <a href="/register" class="nav-link">Register</a>
        {/if}
    </nav>
</header>

<style>
    .app-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 1rem 2rem;
        background-color: #333;
        color: white;
    }
    .logo a {
        color: white;
        text-decoration: none;
        font-size: 1.5rem;
        font-weight: bold;
    }
    .main-nav {
        display: flex;
        align-items: center;
        gap: 1.5rem;
    }
    .main-nav a,
    .main-nav .welcome-message {
        color: white;
        text-decoration: none;
    }
    .welcome-message:hover {
        text-decoration: underline;
    }
    .btn-logout {
        background-color: #d9534f;
        color: white;
        border: none;
        padding: 0.6rem 1rem;
        border-radius: 4px;
        cursor: pointer;
    }
    .btn-logout:hover {
        background-color: #c9302c;
    }
</style>
