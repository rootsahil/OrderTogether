<script>
	import { initializeAuthStore } from '$lib/authStore.js';
	import Header from '$lib/components/Header.svelte';

	/** @type {import('./$types').LayoutData} */
	export let data;

	// This is the key change. We take the session data loaded from the server
	// and use it to initialize our client-side Svelte store.
	// This ensures the store is in sync before any child page renders.
	initializeAuthStore(data);

</script>

<nav>
	<a href="/">Home</a>
    <a href="/carts">Carts</a>
	<a href="/recipe-recommender">Recipes</a>
</nav>
<Header />

<main class="app-content">
	<slot />
</main>

<style>
	.app-content {
		padding: 1rem;
	}
</style>