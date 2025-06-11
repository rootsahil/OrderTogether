<script>
	import { auth, DJANGO_API_URL } from '$lib/authStore.js';
	import { page } from '$app/stores';
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';
	import backgroundImage from '$lib/assets/kitchen_background.png';

	export let data;
	let { kitchen } = data;

	// State for modals
	let showInviteModal = false;
	let showLeaveModal = false;

	// --- Admin Invite Logic ---
	let inviteLink = '';
	let isGeneratingLink = false;
	let copyButtonText = 'Copy Link';

	// This function calls the backend to get a unique invite link
	async function generateInviteLink() {
		isGeneratingLink = true;
		copyButtonText = 'Copy Link';
		const kitchenId = $page.params.id;
		const csrfToken = $auth.csrfToken;
		try {
			const response = await fetch(`${DJANGO_API_URL}/api/kitchens/${kitchenId}/create-invite/`, {
				method: 'POST',
				headers: { 'X-CSRFToken': csrfToken },
				credentials: 'include'
			});
			if (!response.ok) throw new Error('Could not generate invitation link.');
			const inviteData = await response.json();
			inviteLink = inviteData.invite_link;
		} catch (err) {
			console.error('Invite link error:', err);
			inviteLink = 'An error occurred. Please try again.';
		}
		isGeneratingLink = false;
	}

	// --- Member Leave Logic ---
	let isLeaving = false;
	let leaveError = '';

	async function leaveKitchen() {
		isLeaving = true;
		leaveError = '';
		const kitchenId = $page.params.id;
		const csrfToken = $auth.csrfToken;
		try {
			const response = await fetch(`${DJANGO_API_URL}/api/kitchens/${kitchenId}/leave/`, {
				method: 'POST',
				headers: { 'X-CSRFToken': csrfToken },
				credentials: 'include'
			});
			const responseData = await response.json();
			if (!response.ok) throw new Error(responseData.error || 'Failed to leave kitchen.');
			alert(responseData.message);
			goto('/');
		} catch (err) {
			leaveError = err.message;
		}
		isLeaving = false;
	}

	// --- General Functions ---
	function handleOpenInviteModal() {
		showInviteModal = true;
		generateInviteLink();
	}

	function copyLinkToClipboard() {
		navigator.clipboard.writeText(inviteLink).then(() => {
			copyButtonText = 'Copied!';
		});
	}

	function handleKeydown(event) {
		if (event.key === 'Escape') {
			showInviteModal = false;
			showLeaveModal = false;
		}
	}

	onMount(() => {
		window.addEventListener('keydown', handleKeydown);
		return () => {
			window.removeEventListener('keydown', handleKeydown);
		};
	});
</script>

{#if kitchen}
	<svelte:head>
		<title>Kitchen: {kitchen.name}</title>
	</svelte:head>

	<div class="page-with-background" style="background-image: url({backgroundImage})">
		<div class="page-container">
			<div class="page-header">
				<h1>{kitchen.name}</h1>
				{#if $auth.user?.id === kitchen.admin.id}
					<p class="subtitle">This is your control center for this kitchen.</p>
				{:else}
					<p class="subtitle">Welcome to your kitchen hub!</p>
				{/if}
			</div>

			<div class="content-area">
				<div class="card">
					<h2>Members</h2>
					<div class="member-list">
						{#each kitchen.members as member (member.id)}
							<div class="member-item" title={member.username}>
								<div class="avatar">
									{#if member.profile_picture_url}
										<img src="{DJANGO_API_URL}{member.profile_picture_url}" alt={member.username} />
									{:else}
										<span>{member.username.charAt(0).toUpperCase()}</span>
									{/if}
								</div>
								<span class="member-name">{member.username}</span>
								{#if member.id === kitchen.admin.id}<span class="admin-badge">Admin</span>{/if}
							</div>
						{/each}
					</div>

					{#if $auth.user?.id === kitchen.admin.id}
						<button class="btn btn-secondary" on:click={handleOpenInviteModal}>+ Invite New Members</button>
					{/if}
				</div>

				<div class="card">
					<h2>Group Order</h2>
					{#if kitchen.delivery_day !== null}
						{#if kitchen.active_order}
							<p class="status-active">Shopping is open! Add items before the deadline.</p>
							<a href="/orders/{kitchen.active_order.id}" class="btn btn-primary">+ Add Items to My Basket</a>
						{:else}
							<p class="status-inactive">The next order cycle will begin soon.</p>
						{/if}
					{:else}
						<p class="status-inactive">This kitchen doesn't have a weekly delivery schedule yet.</p>
						{#if $auth.user?.id === kitchen.admin.id}
							<a href="/kitchens/{kitchen.id}/schedule" class="btn btn-primary">Set Up Weekly Delivery</a>
						{/if}
					{/if}
				</div>
			</div>

			<div class="actions-footer">
				{#if $auth.user?.id === kitchen.admin.id}
					<a href="/kitchens/{kitchen.id}/schedule" class="settings-link">⚙️ Kitchen Settings</a>
				{:else}
					<button class="btn btn-danger" on:click={() => (showLeaveModal = true)}>Leave this Kitchen</button>
				{/if}
			</div>
		</div>

		{#if showInviteModal}
			<div class="modal-backdrop" on:click={() => (showInviteModal = false)}>
				<div class="modal-content" on:click|stopPropagation>
					<h2>Invite Members to {kitchen.name}</h2>
					<p>Share this link with your flatmates. It will expire in 48 hours.</p>
					{#if isGeneratingLink}
						<div class="link-box loading">Generating link...</div>
					{:else}
						<div class="link-box">
							<input type="text" readonly value={inviteLink} />
							<button on:click={copyLinkToClipboard} disabled={!inviteLink || inviteLink.includes('error')}>{copyButtonText}</button>
						</div>
					{/if}
					<button class="btn-close" on:click={() => (showInviteModal = false)}>Close</button>
				</div>
			</div>
		{/if}

		{#if showLeaveModal}
			<div class="modal-backdrop" on:click={() => (showLeaveModal = false)}>
				<div class="modal-content" on:click|stopPropagation>
					<h2>Leave {kitchen.name}?</h2>
					<p>Are you sure? If you leave, you will need a new invitation to rejoin.</p>
					{#if leaveError}<p class="error-message">{leaveError}</p>{/if}
					<div class="modal-buttons">
						<button class="btn btn-secondary" on:click={() => (showLeaveModal = false)} disabled={isLeaving}>Cancel</button>
						<button class="btn btn-danger" on:click={leaveKitchen} disabled={isLeaving}>
							{#if isLeaving}Leaving...{:else}Yes, Leave Kitchen{/if}
						</button>
					</div>
				</div>
			</div>
		{/if}
	</div>
{/if}

<style>
	.page-with-background {
		background-size: cover;
		background-position: center;
		background-repeat: no-repeat;
		min-height: 100vh;
		width: 100%;
	}
	.page-container {
		max-width: 1100px;
		margin: 3rem auto;
		padding: 1rem;
		font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
	}
	.page-header {
		text-align: center;
		margin-bottom: 3rem;
	}
	.page-header h1 {
		font-size: 2.5rem;
		font-weight: 800;
		color: #1a202c;
	}
	.page-header .kitchen-name {
		color: #4f46e5;
	}
	.page-header .subtitle {
		font-size: 1.1rem;
		color: #4a5568;
		margin-top: 0.5rem;
	}
	.content-area {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
		gap: 2rem;
		align-items: start;
	}
	.card {
		background: white;
		padding: 2rem;
		border-radius: 16px;
		box-shadow: 0 4px 12px rgba(0, 0, 0, 0.07);
	}
	.card h2 {
		margin-top: 0;
		font-size: 1.5rem;
		border-bottom: 1px solid #f1f5f9;
		padding-bottom: 0.75rem;
		margin-bottom: 1rem;
	}
	.member-list {
		list-style-type: none;
		padding-left: 0;
	}
	.member-item {
		display: flex;
		align-items: center;
		gap: 0.75rem;
		background-color: #f8fafc;
		padding: 0.5rem 1rem;
		border-radius: 8px;
		margin-bottom: 0.5rem;
	}
	.avatar {
		width: 36px;
		height: 36px;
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
		font-weight: 500;
	}
	.admin-badge {
		font-size: 0.75rem;
		background: #fee2e2;
		color: #991b1b;
		padding: 0.15rem 0.5rem;
		border-radius: 99px;
		font-weight: 600;
		margin-left: auto;
	}
	.status-active {
		color: #166534;
	}
	.status-inactive {
		color: #64748b;
	}
	.actions-footer {
		text-align: center;
		margin-top: 3rem;
		padding-top: 2rem;
		border-top: 1px solid #e5e7eb;
	}
    .settings-link {
        color: #4f46e5;
        text-decoration: none;
        font-weight: 500;
    }
	.btn {
		padding: 0.75rem 1.5rem;
		border-radius: 8px;
		font-weight: 600;
		cursor: pointer;
		border: none;
		transition: background-color 0.2s;
        text-decoration: none;
        display: inline-block;
	}
	.btn-primary {
		background-color: #10b981;
		color: white;
	}
	.btn-secondary {
		background-color: #e5e7eb;
		color: #1f2937;
		margin-top: 1rem;
	}
	.btn-danger {
		background-color: #ef4444;
		color: white;
	}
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
		padding: 2rem;
		border-radius: 12px;
		max-width: 500px;
		width: 90%;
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
	}
	.link-box input {
		flex-grow: 1;
		padding: 0.8rem;
		border: 1px solid #d1d5db;
		border-radius: 8px;
	}
	.btn-close {
		display: block;
		margin: 1.5rem auto 0;
		background: none;
		border: none;
		color: #6b7280;
	}
	.error-message {
		color: #b91c1c;
	}
</style>