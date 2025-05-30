<script lang="ts">
	import '../styles.css';
	let { children } = $props();
</script>

<nav>
	<a href="/">home</a>
	<a href="/items">items</a>
    <a href="/carts">carts</a>
</nav>

{@render children()}