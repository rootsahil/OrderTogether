<script>
    import { initializeAuthStore } from "$lib/authStore.js";
    import Sidebar from "$lib/components/Sidebar.svelte"; // Import the sidebar
    import "./global.css";

    /** @type {import('./$types').LayoutData} */
    export let data;

    // Initialize our client-side auth store with data from the server
    initializeAuthStore(data);
</script>

<svelte:head>
    <!-- 1️⃣ brand font – include ONCE, here -->
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
</svelte:head>

<div class="app-shell">
    <Sidebar />

    <main class="main-content">
        <slot />
    </main>
</div>

<style>
    /* NOTE: structure is the same; just switched to CSS vars we’ll define in global.css */
    .app-shell {
        display:grid;
        grid-template-columns:280px 1fr;
        height:100vh;
        background:#f8fafc;
        font-family:"Poppins", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    .main-content {
        overflow-y:auto;
        padding:2rem 3rem;

        /* subtle animated BG that matches dashboard */
        background:linear-gradient(-45deg, var(--brand-grad-stops));
        background-size:400% 400%;
        animation:breathing-gradient 15s ease infinite;
    }

    @media (max-width:768px){
        .app-shell{grid-template-columns:1fr;}
    }
</style>