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
        class:collapsed={$sidebarCollapsed}
        class={$page.url.pathname === "/catalogue"
            ? ""
            : "main-content" +
              ($page.url.pathname === "/login"
                  ? ` login-main ${$loginRole === "KITCHEN_ADMIN" ? "admin-theme" : "chef-theme"}`
                  : "")}
    >
        {#if children}
            {@render children()}
        {/if}
    </main>
</div>

<style>
    .app-shell {
        /* display: grid; */
        /* Sidebar width and main content */
        grid-template-columns: 280px 1fr;
        display: flex;
        height: 100vh;
        background: #f8fafc;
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

    /* Media query for smaller screens */
    @media (max-width: 768px) {
        .app-shell {
            /* On mobile, stack them and hide the sidebar by default */
            /* You would need a button to toggle the sidebar's visibility */
            grid-template-columns: 1fr;
        }
        /* You'd also add logic to hide the Sidebar component on mobile and show a burger menu */
    }
</style>
