<script lang="ts">
	import "../../styles.css";
	let { children } = $props();

	import { logoutUser } from "$lib/authStore";
</script>

<nav
	style="display: flex; justify-content: space-between; align-items: center;"
>
	<div>
		<a href="/">Home</a>
		<a href="/catalogue">Products</a>
		<a href="/carts">Carts</a>
		<a href="/recipe-recommender">Recipes</a>
	</div>
	<button onclick={logoutUser} style="margin-left: auto;">Logout</button>
</nav>

{@render children()}
