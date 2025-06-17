<script>
	import { goto } from '$app/navigation';
	import { auth } from '$lib/authStore.js';
	import { baseURL } from '$lib/constants';
	import { page } from '$app/stores';

	export let data;
	let { kitchen } = data;
	const kitchenId = $page.params.id;

	// These are now reactive statements. They will safely update
	// when `kitchen` becomes available, preventing a crash.
	$: deliveryDay = kitchen?.delivery_day?.toString() || '';
	$: deliveryTimeSlot = kitchen?.delivery_time_slot || '';

	let isLoading = false;
	let errorMessage = '';

	async function handleSetSchedule() {
		if (!deliveryDay || !deliveryTimeSlot) {
			errorMessage = 'Please select both a day and a time slot.';
			return;
		}
		isLoading = true;
		errorMessage = '';
		const csrfToken = $auth.csrfToken;

		try {
			const response = await fetch(`${baseURL}/api/kitchens/${kitchenId}/schedule/`, {
				method: 'PATCH',
				headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
				credentials: 'include',
				body: JSON.stringify({
					delivery_day: parseInt(deliveryDay),
					delivery_time_slot: deliveryTimeSlot
				})
			});

			if (!response.ok) {
				const responseData = await response.json();
				throw new Error(responseData.error || 'Failed to set schedule.');
			}

			alert('Kitchen schedule has been updated!');
			goto(`/kitchens/${kitchenId}`);
		} catch (err) {
			errorMessage = err.message;
		}
		isLoading = false;
	}
</script>

<svelte:head>
	<title>Set Delivery Schedule for {kitchen.name}</title>
</svelte:head>

{#if kitchen}
	<div class="page-container">
		<div class="form-card">
			<h1>Set Weekly Delivery Schedule</h1>
			<p>Choose a day and time for your kitchen's recurring weekly delivery.</p>

			<form on:submit|preventDefault={handleSetSchedule} class="form-content">
				<div class="form-group">
					<label for="delivery-day">Delivery Day</label>
					<select id="delivery-day" bind:value={deliveryDay} required>
						<option value="" disabled>Select a day...</option>
						<option value="0">Monday</option>
						<option value="1">Tuesday</option>
						<option value="2">Wednesday</option>
						<option value="3">Thursday</option>
						<option value="4">Friday</option>
						<option value="5">Saturday</option>
						<option value="6">Sunday</option>
					</select>
				</div>

				<div class="form-group">
					<label for="time-slot">Delivery Time Slot</label>
					<select id="time-slot" bind:value={deliveryTimeSlot} required>
						<option value="" disabled>Select a time...</option>
						<option value="MORNING">Morning (9am-12pm)</option>
						<option value="AFTERNOON">Afternoon (1pm-4pm)</option>
						<option value="EVENING">Evening (5pm-8pm)</option>
					</select>
				</div>

				<button type="submit" class="btn btn-primary" disabled={isLoading}>
					{#if isLoading}Saving...{:else}Save Schedule{/if}
				</button>
			</form>

			{#if errorMessage}
				<p class="error-message">{errorMessage}</p>
			{/if}

			<div class="back-action">
				<a href="/kitchens/{kitchenId}">&larr; Back to Kitchen Hub</a>
			</div>
		</div>
	</div>
{/if}

<style>
	.page-container {
		display: flex;
		justify-content: center;
		align-items: center;
		min-height: 80vh;
		padding: 2rem;
		background-color: #f8fafc;
	}
	.form-card {
		background: white;
		padding: 2.5rem;
		border-radius: 12px;
		box-shadow: 0 5px 15px rgba(0, 0, 0, 0.08);
		width: 100%;
		max-width: 500px;
	}
	h1 {
		margin-top: 0;
		font-size: 1.75rem;
		text-align: center;
	}
	p {
		color: #555;
		margin-bottom: 2rem;
		text-align: center;
	}
	.form-content {
		display: flex;
		flex-direction: column;
		gap: 1.5rem;
	}
	.form-group {
		display: flex;
		flex-direction: column;
		text-align: left;
	}
	label {
		font-weight: 500;
		margin-bottom: 0.5rem;
	}
	select {
		padding: 0.75rem;
		font-size: 1rem;
		border: 1px solid #ccc;
		border-radius: 8px;
	}
	.btn-primary {
		background-color: #10b981;
		color: white;
		border: none;
		padding: 0.8rem;
		cursor: pointer;
		font-size: 1rem;
		margin-top: 1rem;
	}
	.error-message {
		color: red;
		text-align: center;
		margin-top: 1rem;
	}
	.back-action {
		text-align: center;
		margin-top: 1.5rem;
	}
	a {
		color: #10b981;
		text-decoration: none;
	}
</style>