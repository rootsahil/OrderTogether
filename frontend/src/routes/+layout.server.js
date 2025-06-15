import { DJANGO_API_URL } from '$lib/authStore.js';

/** @type {import('./$types').LayoutServerLoad} */
export async function load({ fetch, request }) {
    const cookie = request.headers.get('cookie') ?? '';
    const res = await fetch(`${DJANGO_API_URL}/api/auth/check-status/`, {
        headers: { cookie },
        credentials: 'include'
    });
    if (res.ok) {
        return await res.json();
    }
    return { isAuthenticated: false, user: null };
}