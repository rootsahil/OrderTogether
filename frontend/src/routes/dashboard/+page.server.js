// FILE: src/routes/dashboard/+page.server.js
import { DJANGO_API_URL } from '$lib/authStore.js';
import { redirect, error } from '@sveltejs/kit';

export const ssr = false;

/** @type {import('./$types').PageServerLoad} */
export async function load({ fetch, parent, request }) {
    const { isAuthenticated, user } = await parent();

    console.log('isAuthenticated:', isAuthenticated);

    // If a guest somehow gets here, send them to the login page.
    if (!isAuthenticated) {
        throw redirect(303, '/login');
    }

    if (user.role === 'ADMIN') {
        const response = await fetch(`${DJANGO_API_URL}/api/kitchens/managed/`, {
            headers: { 'Cookie': request.headers.get('Cookie') || '' }
        });

        if (!response.ok) {
            // If the API fails, show an error instead of the wrong page.
            throw error(500, 'Could not load admin dashboard data.');
        }
        const managedKitchens = await response.json();
        return { status: 'admin', kitchens: managedKitchens };
    }

    if (user.role === 'MEMBER') {
        const response = await fetch(`${DJANGO_API_URL}/api/kitchens/member-of/`, {
            headers: { 'Cookie': request.headers.get('Cookie') || '' }
        });

        if (response.ok) {
            const memberKitchen = await response.json();
            // Instead of redirecting, return the kitchen data
            return { status: 'member', kitchen: memberKitchen };
        }

        if (response.status === 404) {
            // Member is not in a kitchen yet
            return { status: 'member_no_kitchen' };
        }

        // Handle other possible errors
        throw error(500, 'Could not load member dashboard data.');
    }

    // Fallback for any other authenticated role we haven't planned for
    return { status: 'authenticated_fallback' };
}