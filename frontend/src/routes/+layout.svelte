<script>
    import { initializeAuthStore } from "$lib/authStore.js";
    import Sidebar from "$lib/components/Sidebar.svelte";
    import { page } from "$app/stores";
    import { loginRole } from "$lib/stores.js";
    import "../styles.css";
    import { writable } from "svelte/store";

    let { data, children } = $props();

    // Create a writable store for sidebar collapsed state
    export const sidebarCollapsed = writable(false);

    // Initialize our client-side auth store with data from the server
    initializeAuthStore(data);
</script>

<div class="app-shell">
    <Sidebar bind:collapsed={$sidebarCollapsed} />
    <main
        class="main-content
            {$page.url.pathname === '/login'
            ? `login-main ${$loginRole === 'KITCHEN_ADMIN' ? 'admin-theme' : 'chef-theme'}`
            : ''}"
        class:collapsed={$sidebarCollapsed}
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
        display: flex;
        height: 100vh;
        background: #f8fafc; /* Fallback background */
    }
    .sidebar-container {
        flex-shrink: 0;
    }
    .main-content {
        flex: 1 1 0%;
        transition: margin-left 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        margin-left: var(--sidebar-expanded-width);
        overflow-y: auto; /* Allows content to scroll */
        padding: 2rem 3rem;

        /* The 'living' background - a subtle animation */
        background: linear-gradient(-45deg, #eef2ff, #f0fdf4, #fffbeb, #fef2f2);
        background-size: 400% 400%;
        animation: gradient-flow 15s ease infinite;
    }
    .main-content.collapsed {
        margin-left: var(--sidebar-collapsed-width);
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
