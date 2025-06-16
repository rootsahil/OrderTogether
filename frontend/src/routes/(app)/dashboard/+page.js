import { auth } from '$lib/authStore.js';
import { baseURL } from '$lib/constants';
import { redirect } from '@sveltejs/kit';

/** @type {import('./$types').PageLoad} */
export async function load({ fetch }) {
    let isAuthenticated, user;
    // Get the current value from the Svelte store
    auth.subscribe(value => {
        isAuthenticated = value.isAuthenticated;
        user = value.user;
    })();

    // If a guest somehow gets here, send them to the login page.
    if (!isAuthenticated) {
        throw redirect(303, '/login');
    }

    if (user?.role === 'ADMIN') {
        const response = await fetch(`${baseURL}/api/kitchens/managed/`, {
            credentials: 'include'
        });

        // If the API fails, show an error instead of the wrong page.
        if (!response.ok) {
            throw new Error('Could not load admin dashboard data.');
        }

        const managedKitchens = await response.json();
        return { status: 'admin', kitchens: managedKitchens };
    }

    if (user?.role === 'MEMBER') {
        const response = await fetch(`${baseURL}/api/kitchens/member-of/`, {
            credentials: 'include'
        });

        if (response.ok) {
            const memberKitchen = await response.json();
            return { status: 'member', kitchen: memberKitchen };
        }

        if (response.status === 404) {
            return { status: 'member_no_kitchen' };
        }
        throw new Error('Could not load member dashboard data.');
    }

    return { status: 'authenticated_fallback' };
}