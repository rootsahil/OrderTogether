<script>
    import { initializeAuthStore } from "$lib/authStore.js";
    import Sidebar from "$lib/components/Sidebar.svelte"; // Import the sidebar
    import "./global.css";

    /** @type {import('./$types').LayoutData} */
    export let data;

    // Initialize our client-side auth store with data from the server
    initializeAuthStore(data);
</script>

<div class="app-shell">
    <Sidebar />

    <main class="main-content">
        <slot />
    </main>
</div>

<style>
    .app-shell {
        display: grid;
        /* Sidebar width and main content */
        grid-template-columns: 280px 1fr; 
        height: 100vh;
        background: #f8fafc;
    }
    .main-content {
        overflow-y: auto; /* Allows content to scroll */
        padding: 2rem 3rem;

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