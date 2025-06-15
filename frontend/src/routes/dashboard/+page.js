import { DJANGO_API_URL } from '$lib/authStore.js';
import { redirect } from '@sveltejs/kit';

/** @type {import('./$types').PageLoad} */
export async function load({ fetch, parent }) {
    const { isAuthenticated, user } = await parent();

    if (!isAuthenticated) {
        throw redirect(303, '/login');
    }

    if (user?.role === 'ADMIN') {
        const response = await fetch(`${DJANGO_API_URL}/api/kitchens/managed/`, {
            credentials: 'include'
        });

        if (!response.ok) {
            throw new Error('Could not load admin dashboard data.');
        }

        const managedKitchens = await response.json();
        return { status: 'admin', kitchens: managedKitchens };
    }

    if (user?.role === 'MEMBER') {
        const response = await fetch(`${DJANGO_API_URL}/api/kitchens/member-of/`, {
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