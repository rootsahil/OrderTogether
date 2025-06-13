import { DJANGO_API_URL } from '$lib/authStore.js';
import { error } from '@sveltejs/kit';

/** @type {import('./$types').PageLoad} */
export async function load({ fetch, params }) {
	const kitchenId = params.id;

	try {
		// The CSRF token logic was removed here because it's not needed for a GET request
		// and it was breaking server-side rendering.
		const response = await fetch(`${DJANGO_API_URL}/api/kitchens/${kitchenId}/`, {
			credentials: 'include'
		});

		if (response.status === 404) {
			throw error(404, 'Kitchen not found');
		}
		if (response.status === 403) {
			throw error(403, 'You do not have permission to view this kitchen.');
		}
		if (!response.ok) {
			throw error(response.status, 'Failed to load kitchen data');
		}

		const kitchen = await response.json();
		return { kitchen }; // Pass kitchen data to the svelte page
	} catch (err) {
		// If the error is a SvelteKit error, re-throw it.
		// Otherwise, create a generic 500 error.
		if (err.status) throw err;
		throw error(500, err.message || 'An unexpected error occurred while fetching kitchen data.');
	}
}