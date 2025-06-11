<script lang="ts">
	import '../../styles.css';
	let { children } = $props();
</script>

<nav>
	<a href="/">Home</a>
	<a href="/catalogue">Products</a>
    <a href="/carts">Carts</a>
	<a href="/recipe-recommender">Recipes</a>
</nav>

{@render children()}