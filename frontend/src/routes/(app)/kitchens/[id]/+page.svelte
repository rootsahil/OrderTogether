<script>
	// --- All your existing script logic from the top of the file remains the same ---
	import { auth } from "$lib/authStore.js";
	import { baseURL } from "$lib/constants";
	import { page } from "$app/stores";
	import { goto } from "$app/navigation";
	import { onMount } from "svelte";
	import { baseURL } from "$lib/constants.js";

	export let data;
	let { kitchen } = data;

	let showInviteModal = false;
	let showLeaveModal = false;
	let inviteLink = "";
	let isGeneratingLink = false;
	let copyButtonText = "Copy Link";
	let isLeaving = false;
	let leaveError = "";

	async function generateInviteLink() {
		isGeneratingLink = true;
		copyButtonText = "Copy Link";
		const kitchenId = $page.params.id;
		const csrfToken = $auth.csrfToken;
		try {
			const response = await fetch(
				`${baseURL}/api/kitchens/${kitchenId}/create-invite/`,
				{
					method: "POST",
					headers: { "X-CSRFToken": csrfToken },
					credentials: "include",
				},
			);
			if (!response.ok)
				throw new Error("Could not generate invitation link.");
			const inviteData = await response.json();
			inviteLink = inviteData.invite_link;
		} catch (err) {
			console.error("Invite link error:", err);
			inviteLink = "An error occurred. Please try again.";
		}
		isGeneratingLink = false;
	}

	async function leaveKitchen() {
		isLeaving = true;
		leaveError = "";
		const kitchenId = $page.params.id;
		const csrfToken = $auth.csrfToken;
		try {
			const response = await fetch(
				`${baseURL}/api/kitchens/${kitchenId}/leave/`,
				{
					method: "POST",
					headers: { "X-CSRFToken": csrfToken },
					credentials: "include",
				},
			);
			const responseData = await response.json();
			if (!response.ok)
				throw new Error(
					responseData.error || "Failed to leave kitchen.",
				);
			alert(responseData.message);
			goto("/dashboard");
		} catch (err) {
			leaveError = err.message;
		}
		isLeaving = false;
	}

	function handleOpenInviteModal() {
		showInviteModal = true;
		generateInviteLink();
	}

	function copyLinkToClipboard() {
		navigator.clipboard.writeText(inviteLink).then(() => {
			copyButtonText = "Copied!";
		});
	}
</script>

<svelte:head>
	<title>{data.kitchen?.name || "Kitchen Hub"} | Together</title>
	<link rel="preconnect" href="https://fonts.googleapis.com" />
	<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
	<link
		href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap"
		rel="stylesheet"
	/>
</svelte:head>

<div class="page-background">
	{#if kitchen}
		<div class="page-container">
			<header class="page-header">
				<a href="/dashboard" class="back-link"
					>&larr; Back to All Kitchens</a
				>
				<h1>{kitchen.name}</h1>
				{#if $auth.user?.id === kitchen.admin.id}
					<p class="subtitle">
						This is your control center. Manage members and orders.
					</p>
				{:else}
					<p class="subtitle">
						Your shared space for group orders. Let's get cooking!
					</p>
				{/if}
			</header>

			<div class="content-grid">
				<div class="card members-card">
					<h2>Kitchen Crew ({kitchen.members.length})</h2>
					<div class="member-list">
						{#each kitchen.members as member (member.id)}
							<div class="member-item">
								<div class="avatar">
									{#if member.profile_picture_url}
										<img
											src="${baseURL}{member.profile_picture_url}"
											alt={member.username}
										/>
									{:else}
										<span
											>{member.username
												.charAt(0)
												.toUpperCase()}</span
										>
									{/if}
								</div>
								<span class="member-name"
									>{member.username}</span
								>
								{#if member.id === kitchen.admin.id}<span
										class="admin-badge">Admin</span
									>{/if}
							</div>
						{/each}
					</div>
					{#if $auth.user?.id === kitchen.admin.id}
						<button
							class="btn btn-invite"
							on:click={handleOpenInviteModal}
						>
							+ Invite New Members
						</button>
					{/if}
				</div>

				<div class="card order-card">
					<h2>Group Order Status</h2>
					{#if kitchen.delivery_day !== null}
						{#if kitchen.active_order}
							<div class="status-box active">
								<span class="status-icon">🛒</span>
								<p class="status-title">Shopping is Open!</p>
								<p>
									Add items to your basket before the
									deadline.
								</p>
								<a
									href="/orders/{kitchen.active_order.id}"
									class="btn btn-primary">View Group Order</a
								>
							</div>
						{:else}
							<div class="status-box inactive">
								<span class="status-icon">⏳</span>
								<p class="status-title">
									Next Order Starting Soon
								</p>
								<p>
									The next order cycle for your weekly {kitchen.delivery_day_display}
									delivery will begin shortly.
								</p>
							</div>
						{/if}
					{:else}
						<div class="status-box schedule-needed">
							<span class="status-icon">✏️</span>
							<p class="status-title">Set a Schedule!</p>
							<p>
								This kitchen needs a weekly delivery day to
								start creating group orders.
							</p>
							{#if $auth.user?.id === kitchen.admin.id}
								<a
									href="/kitchens/{kitchen.id}/schedule"
									class="btn btn-secondary"
									>Set Up Delivery Schedule</a
								>
							{/if}
						</div>
					{/if}
				</div>
			</div>

			<div class="actions-footer">
				{#if $auth.user?.id === kitchen.admin.id}
					<a
						href="/kitchens/{kitchen.id}/schedule"
						class="settings-link">⚙️ Kitchen Settings</a
					>
				{:else}
					<button
						class="btn btn-danger"
						on:click={() => (showLeaveModal = true)}
					>
						Leave this Kitchen
					</button>
				{/if}
			</div>
		</div>

		{#if showInviteModal}
			<div
				class="modal-backdrop"
				on:click={() => (showInviteModal = false)}
			>
				<div class="modal-content" on:click|stopPropagation>
					<h2>Invite Members to {kitchen.name}</h2>
					<p>
						Share this link with your flatmates. It will expire in
						48 hours.
					</p>

					{#if isGeneratingLink}
						<div class="link-box loading">Generating link...</div>
					{:else}
						<div class="link-box">
							<input
								type="text"
								readonly
								bind:value={inviteLink}
							/>
							<button
								class="btn-copy"
								on:click={copyLinkToClipboard}
								disabled={!inviteLink ||
									inviteLink.includes("error")}
								>{copyButtonText}</button
							>
						</div>
					{/if}

					<button
						class="btn-close"
						on:click={() => (showInviteModal = false)}>Close</button
					>
				</div>
			</div>
		{/if}

		{#if showLeaveModal}
			<div
				class="modal-backdrop"
				on:click={() => (showLeaveModal = false)}
			>
				<div class="modal-content" on:click|stopPropagation>
					<h2>Leave {kitchen.name}?</h2>
					<p>
						Are you sure? If you leave, you will need a new
						invitation to rejoin.
					</p>
					{#if leaveError}<p class="error-text">{leaveError}</p>{/if}
					<div class="modal-buttons">
						<button
							class="btn btn-secondary"
							on:click={() => (showLeaveModal = false)}
							disabled={isLeaving}>Cancel</button
						>
						<button
							class="btn btn-danger"
							on:click={leaveKitchen}
							disabled={isLeaving}
						>
							{#if isLeaving}Leaving...{:else}Yes, Leave Kitchen{/if}
						</button>
					</div>
				</div>
			</div>
		{/if}
	{/if}
</div>

<style>
	:root {
		--brand-primary: #10b981; /* A vibrant green */
		--brand-secondary: #3b82f6; /* A friendly blue */
		--brand-danger: #ef4444; /* A soft red for danger actions */
		--text-dark: #1a202c;
		--text-light: #4a5568;
		--bg-light: #f7fafc;
		--border-color: #e2e8f0;
		--font-family: "Poppins", -apple-system, BlinkMacSystemFont, "Segoe UI",
			Roboto, Helvetica, Arial, sans-serif;
	}

	.page-background {
		background-color: var(--bg-light);
		min-height: 100vh;
		font-family: var(--font-family);
	}

	.page-container {
		max-width: 1100px;
		margin: 0 auto;
		padding: 2rem;
	}

	.page-header {
		text-align: center;
		margin-bottom: 3rem;
	}

	.back-link {
		display: block;
		margin-bottom: 1rem;
		color: var(--text-light);
		text-decoration: none;
		font-weight: 500;
	}

	h1 {
		font-size: 3rem;
		font-weight: 800;
		color: var(--text-dark);
		line-height: 1.1;
	}

	.subtitle {
		font-size: 1.15rem;
		color: var(--text-light);
		margin-top: 0.5rem;
	}

	.content-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
		gap: 2rem;
		align-items: flex-start;
	}

	.card {
		background: white;
		padding: 2rem;
		border-radius: 16px;
		box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
		border: 1px solid var(--border-color);
	}

	.card h2 {
		margin-top: 0;
		font-size: 1.5rem;
		border-bottom: 1px solid var(--border-color);
		padding-bottom: 0.75rem;
		margin-bottom: 1.5rem;
	}

	/* Members Card Styles */
	.member-list {
		display: flex;
		flex-direction: column;
		gap: 0.75rem;
	}
	.member-item {
		display: flex;
		align-items: center;
		gap: 1rem;
		padding: 0.75rem;
		border-radius: 8px;
		background-color: #f8fafc;
	}
	.avatar {
		width: 40px;
		height: 40px;
		border-radius: 50%;
		background-color: #e0e7ff;
		display: flex;
		align-items: center;
		justify-content: center;
		font-weight: bold;
		color: #4338ca;
		overflow: hidden;
		flex-shrink: 0;
	}
	.avatar img {
		width: 100%;
		height: 100%;
		object-fit: cover;
	}
	.member-name {
		font-weight: 600;
	}
	.admin-badge {
		font-size: 0.75rem;
		background: #e0e7ff;
		color: #4338ca;
		padding: 0.2rem 0.6rem;
		border-radius: 99px;
		font-weight: 700;
		margin-left: auto;
	}
	.btn {
		width: 100%;
		margin-top: 1.5rem;
		padding: 0.75rem;
		border: none;
		border-radius: 8px;
		font-weight: 600;
		cursor: pointer;
		font-size: 1rem;
		transition: all 0.2s;
	}
	.btn-invite {
		background-color: #f1f5f9;
		color: var(--text-dark);
	}
	.btn-invite:hover {
		background-color: #e2e8f0;
	}
	.btn-primary {
		background-color: var(--brand-primary);
		color: white;
		text-align: center;
		text-decoration: none;
		display: block;
	}
	.btn-secondary {
		background-color: var(--brand-secondary);
		color: white;
	}
	.btn-danger {
		background-color: var(--brand-danger);
		color: white;
	}

	/* Order Card Styles */
	.status-box {
		text-align: center;
		padding: 2rem 1rem;
		border-radius: 12px;
	}
	.status-box .status-icon {
		font-size: 2.5rem;
		display: block;
		margin-bottom: 1rem;
	}
	.status-box .status-title {
		font-size: 1.25rem;
		font-weight: 600;
		color: var(--text-dark);
		margin-bottom: 0.5rem;
	}
	.status-box p {
		margin-bottom: 1.5rem;
	}
	.status-box.active {
		background-color: #f0fdf4;
	}
	.status-box.inactive {
		background-color: #f1f5f9;
	}
	.status-box.schedule-needed {
		background-color: #fffbeb;
	}

	/* Footer Actions */
	.actions-footer {
		text-align: center;
		margin-top: 4rem;
		padding-top: 2rem;
		border-top: 1px solid var(--border-color);
	}
	.settings-link {
		color: var(--text-light);
		text-decoration: none;
		font-weight: 500;
	}

	/* --- MODAL STYLES (Previously Missing) --- */
	.modal-backdrop {
		position: fixed;
		top: 0;
		left: 0;
		width: 100%;
		height: 100%;
		background-color: rgba(17, 24, 39, 0.6);
		display: flex;
		justify-content: center;
		align-items: center;
		z-index: 100;
		backdrop-filter: blur(4px);
	}
	.modal-content {
		background: white;
		padding: 2.5rem;
		border-radius: 16px;
		max-width: 500px;
		width: 90%;
		text-align: center;
	}
	.modal-content h2 {
		margin-top: 0;
	}
	.modal-buttons {
		display: flex;
		justify-content: flex-end;
		gap: 1rem;
		margin-top: 2rem;
	}
	.link-box {
		display: flex;
		gap: 0.5rem;
		margin-top: 1.5rem;
	}
	.link-box.loading {
		justify-content: center;
		color: var(--text-light);
		font-style: italic;
	}
	.link-box input {
		flex-grow: 1;
		padding: 0.8rem;
		border: 1px solid var(--border-color);
		border-radius: 8px;
		background-color: var(--bg-light);
		font-family: monospace;
	}
	.btn-copy {
		padding: 0 1rem;
		border: none;
		background-color: var(--brand-secondary);
		color: white;
		border-radius: 8px;
		font-weight: 600;
		cursor: pointer;
	}
	.btn-close {
		display: block;
		margin: 2rem auto 0;
		background: none;
		border: none;
		color: var(--text-light);
		font-weight: 500;
		cursor: pointer;
	}
	.error-text {
		color: var(--brand-danger);
	}
</style>
