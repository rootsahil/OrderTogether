<script>
    import { initializeAuthStore } from "$lib/authStore.js";
    import Sidebar from "$lib/components/Sidebar.svelte";
    import { page } from "$app/stores";
    import { loginRole } from "$lib/stores.js";
    import "../styles.css";
    let { data, children } = $props();

    // Initialize our client-side auth store with data from the server
    initializeAuthStore(data);
</script>

<div class="app-shell">
    <Sidebar />
    <main
        class="main-content
            {$page.url.pathname === '/login'
            ? `login-main ${$loginRole === 'KITCHEN_ADMIN' ? 'admin-theme' : 'chef-theme'}`
            : ''}"
    >
        <!-- Render the children passed to this layout -->
        <!-- <nav>
            <a href="/">Home</a>
            <a href="/catalogue">Products</a>
            <a href="/carts">Carts</a>
            <a href="/recipe-recommender">Recipes</a>
        </nav> -->

        {#if children}
            {@render children()}
        {/if}
    </main>
</div>

<style>
    .app-shell {
        display: grid;
        grid-template-columns: 280px 1fr; /* Sidebar width and main content */
        height: 100vh;
        background: #f8fafc; /* Fallback background */
    }
    .main-content {
        overflow-y: auto; /* Allows content to scroll */
        padding: 2rem 3rem;

        /* The 'living' background - a subtle animation */
        background: linear-gradient(-45deg, #eef2ff, #f0fdf4, #fffbeb, #fef2f2);
        background-size: 400% 400%;
        animation: gradient-flow 15s ease infinite;
    }

    @keyframes gradient-flow {
        0% {
            background-position: 0% 50%;
        }
        50% {
            background-position: 100% 50%;
        }
        100% {
            background-position: 0% 50%;
        }
    }

    .main-content.login-main {
        background: none !important;
        animation: none !important;
    }
    .main-content.login-main.chef-theme {
        background: #f0fdf4 !important;
    }
    .main-content.login-main.admin-theme {
        background: #eff6ff !important;
    }
</style>
