<script>
	import { goto } from "$app/navigation";
	import { onMount } from "svelte";

	export let data;

	onMount(async () => {
		// If the user isn't authenticated when they land here, send them to login.
		if (!data.isAuthenticated) {
			goto("/login");
		} else {
			goto("/dashboard");
		}
	});
</script>

<svelte:head>
	<title>Dashboard | Together</title>
</svelte:head>
