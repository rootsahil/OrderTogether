// FILE: frontend/src/routes/join/[token]/+page.js
import { DJANGO_API_URL } from '$lib/authStore.js';
import { error } from '@sveltejs/kit';
import { page } from '$app/stores';

/** @type {import('./$types').PageLoad} */
export async function load({ fetch, params }) {
    const inviteToken = $page.params.token;
    try {
        const response = await fetch(`${DJANGO_API_URL}/api/kitchens/${inviteToken}/join`);
        if (response.status === 404) throw error(404, 'This invitation link is invalid or has expired.');
        if (!response.ok) throw new Error('Could not validate invitation.');
        
        const inviteDetails = await response.json();
        // Pass the invite details (which includes the nested kitchen object) to the page
        return { invite: inviteDetails };
    } catch (err) {
        throw error(500, err.message);
    }
}