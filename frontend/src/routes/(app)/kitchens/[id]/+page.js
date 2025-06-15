// FILE: frontend/src/routes/kitchens/[id]/+page.js

import { DJANGO_API_URL } from '$lib/authStore.js';
import { error } from '@sveltejs/kit';

/** @type {import('./$types').PageLoad} */
export async function load({ fetch, params }) {
    const kitchenId = params.id;
    try {
        // This is the corrected line.
        const response = await fetch(`${DJANGO_API_URL}/api/kitchens/${kitchenId}/`, {
            credentials: 'include',
        });

        if (response.status === 404) throw error(404, 'Kitchen not found');
        if (response.status === 403) throw error(403, 'You do not have permission to view this kitchen.');
        if (!response.ok) throw new Error('An error occurred on the server.');

        const kitchen = await response.json();
        return { kitchen };
    } catch (err) {
        throw error(500, err.message || 'An unexpected error occurred.');
    }
}