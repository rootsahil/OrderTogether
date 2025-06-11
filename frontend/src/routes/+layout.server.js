import { DJANGO_API_URL } from '$lib/authStore.js';

/** @type {import('./$types').LayoutServerLoad} */
export async function load({ fetch, request }) {
	
    console.log('✅ --- +layout.server.js LOAD FUNCTION IS RUNNING! --- ✅');
    
    try {
		// We forward the browser's `Cookie` header to the Django backend.
		// This is how the backend can identify the user's session.
		const response = await fetch(`${DJANGO_API_URL}/api/auth/check-status/`, {
			headers: {
				'Cookie': request.headers.get('Cookie') || ''
			}
		});

		if (response.ok) {
			const data = await response.json();
			// We return the user data and authentication status.
			// This will be available to all pages.
			return {
				isAuthenticated: data.isAuthenticated,
				user: data.user,
				csrfToken: data.csrfToken
			};
		}

		// If the response is not ok, treat the user as logged out.
		return {
			isAuthenticated: false,
			user: null,
			csrfToken: null
		};
	} catch (error) {
		console.error("Failed to fetch auth status in +layout.server.js:", error);
		// In case of a network error, also treat the user as logged out.
		return {
			isAuthenticated: false,
			user: null,
			csrfToken: null
		};
	}
}