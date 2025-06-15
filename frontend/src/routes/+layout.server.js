import { DJANGO_API_URL } from '$lib/authStore.js';

/** @type {import('./$types').LayoutServerLoad} */
export async function load({ fetch, request }) {
    /** @type {RequestInit} */
    const opts = {
        credentials: 'include'
    };

    // Only on the server do we have the original request headers
    if (request) {
        opts.headers = { cookie: request.headers.get('cookie') ?? '' };
    }

    const res = await fetch(`${DJANGO_API_URL}/api/auth/check-status/`, opts);
    if (res.ok) {
        return await res.json(); // { isAuthenticated, user, csrfToken }
    }

    return {
        isAuthenticated: false,
        user: null,
        csrfToken: null
    };
}