<script lang="ts">
    import '../../styles.css';
    import { onMount } from "svelte";

    let { children } = $props();

    let navEl: HTMLElement;
    let navHeight = 0;

    onMount(() => {
        if (navEl) {
            navHeight = navEl.offsetHeight;
        }
        // Optional: Listen for window resize to update navHeight
        const handleResize = () => {
            if (navEl) navHeight = navEl.offsetHeight;
        };
        window.addEventListener('resize', handleResize);
        return () => window.removeEventListener('resize', handleResize);
    });
</script>

<nav bind:this={navEl} class="fixed top-0 left-0 w-full z-40 bg-white shadow-md flex gap-6 px-8 py-4">
    <a href="/">Home</a>
    <a href="/catalogue">Products</a>
    <a href="/carts">Carts</a>
    <a href="/recipe-recommender">Recipes</a>
</nav>

<!-- Spacer uses navHeight -->
<div style="height: {navHeight}px;"></div>

{@render children()}