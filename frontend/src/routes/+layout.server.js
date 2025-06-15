import { DJANGO_API_URL } from '$lib/authStore.js';

/** @type {import('./$types').LayoutServerLoad} */
export async function load({ fetch, request }) {
    /** @type {RequestInit} */
    const opts = {
        credentials: 'include',
        headers: {} // Initialize headers object
    };

    const cookieHeader = request.headers.get('cookie');
    if (cookieHeader) {
        opts.headers['cookie'] = cookieHeader;
    }

    // Log cookie presence and target URL
    console.log(`[+layout.server.js] Attempting to fetch auth status.`);
    console.log(`[+layout.server.js] Cookies being forwarded to Django: ${cookieHeader ? 'Present' : 'Absent'}`);
    // For security, avoid logging the full cookie string in production if it contains sensitive info.
    // console.log(`[+layout.server.js] Cookie header content: ${cookieHeader}`); 
    console.log(`[+layout.server.js] Fetching from URL: ${DJANGO_API_URL}/api/auth/check-status/`);

    try {
        const res = await fetch(`${DJANGO_API_URL}/api/auth/check-status/`, opts);

        // Log response status
        console.log(`[+layout.server.js] Auth status response from Django. Status: ${res.status}`);

        if (res.ok) {
            const data = await res.json();
            console.log('[+layout.server.js] Auth status response OK. Data received:', data);
            return data; // Expected: { isAuthenticated, user, csrfToken }
        } else {
            // Log error response body
            const errorText = await res.text();
            console.error(`[+layout.server.js] Auth status response NOT OK. Status: ${res.status}. Body: ${errorText}`);
            return {
                isAuthenticated: false,
                user: null,
                csrfToken: null
            };
        }
    } catch (error) {
        // Log fetch API call error
        console.error('[+layout.server.js] Fetching auth status FAILED. Error:', error);
        return {
            isAuthenticated: false,
            user: null,
            csrfToken: null
        };
    }
}