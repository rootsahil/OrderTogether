<script>
    import { auth } from '$lib/authStore.js';
    /** @type {import('./$types').PageData} */
    export let data;
</script>

<svelte:head>
	<title>Dashboard | OrderTogether</title>
</svelte:head>

<nav>
	<a href="/">Home</a>
	<a href="/catalogue">Products</a>
    <a href="/carts">Carts</a>
	<a href="/recipe-recommender">Recipes</a>
</nav>

<div class="dashboard-container">
    {#if $auth.isAuthenticated && $auth.user?.is_staff}
		<div class="admin-dashboard">
			<h1>Your Kitchens</h1>
			<p>Select a kitchen to manage or create a new one.</p>

			{#if data.kitchens && data.kitchens.length > 0}
				<ul class="kitchen-list">
					{#each data.kitchens as kitchen}
						<li>
							<a href="/kitchens/{kitchen.id}" class="kitchen-card">
								<span>{kitchen.name}</span>
								<span class="arrow">&rarr;</span>
							</a>
						</li>
					{/each}
				</ul>
			{:else}
				<p>You haven't created any kitchens yet.</p>
			{/if}

			<a href="/kitchens/create" class="btn btn-create">+ Create New Kitchen</a>
		</div>
	{:else if $auth.isAuthenticated && !$auth.user?.is_staff}
		<div class="welcome-message">
			<h1>Welcome to OrderTogether!</h1>
			<p>You are not currently a member of any kitchen.</p>
			<p>To get started, please use an invite link provided by your kitchen's admin.</p>
		</div>
	{:else}
		<div class="welcome-message">
			<h1>Welcome to OrderTogether</h1>
			<p>The easiest way to manage group orders with your flatmates.</p>
			<p>Please log in or register to continue.</p>
			<div class="auth-buttons">
				<a href="/login" class="btn">Login</a>
				<a href="/register" class="btn btn-secondary">Register</a>
			</div>
		</div>
	{/if}
</div>

<style>
	.dashboard-container {
		max-width: 800px;
		margin: 4rem auto;
		padding: 2rem;
		text-align: center;
		font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
	}

	h1 {
		font-size: 2.2rem;
		font-weight: 800;
		color: #1a202c;
		margin-bottom: 0.5rem;
	}

	p {
		font-size: 1.1rem;
		color: #4a5568;
		margin-bottom: 2rem;
	}

	.kitchen-list {
		list-style: none;
		padding: 0;
		margin: 2rem 0;
		text-align: left;
	}

	.kitchen-card {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 1.5rem;
		background-color: #f8fafc;
		border: 1px solid #e2e8f0;
		border-radius: 12px;
		text-decoration: none;
		color: #1a202c;
		font-weight: 600;
		font-size: 1.1rem;
		transition: all 0.2s ease-in-out;
		margin-bottom: 1rem;
	}

	.kitchen-card:hover {
		border-color: #4f46e5;
		background-color: #eef2ff;
		transform: translateY(-2px);
		box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
	}

	.arrow {
		font-size: 1.5rem;
		color: #4f46e5;
		transition: transform 0.2s ease-in-out;
	}

	.kitchen-card:hover .arrow {
		transform: translateX(5px);
	}

	.btn {
		display: inline-block;
		padding: 0.75rem 1.5rem;
		border-radius: 8px;
		font-weight: 600;
		text-decoration: none;
		transition: background-color 0.2s;
		background-color: #4f46e5;
		color: white;
	}

	.btn-create {
		margin-top: 1rem;
	}

	.btn-secondary {
		background-color: #e2e8f0;
		color: #1a202c;
	}

	.auth-buttons {
		display: flex;
		gap: 1rem;
		justify-content: center;
	}
</style>