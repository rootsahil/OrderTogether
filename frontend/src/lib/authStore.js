// src/lib/authStore.js
import { writable } from 'svelte/store';
import { baseURL } from './constants';

export const DJANGO_API_URL = baseURL;

const initialAuthState = {
	isAuthenticated: false,
	user: null,
	isLoading: false, // isLoading is now false by default, the server provides the initial state.
	csrfToken: null
};

export const auth = writable(initialAuthState);

/**
 * Initializes the auth store with data from the server-side load function.
 * This should be called from the root +layout.svelte.
 * @param {{isAuthenticated: boolean, user: object|null, csrfToken: string|null}} sessionData
 */
export function initializeAuthStore(sessionData) {
	auth.set({
		isAuthenticated: sessionData.isAuthenticated,
		user: sessionData.user,
		csrfToken: sessionData.csrfToken,
		isLoading: false // The initial load from the server is complete.
	});
}


export async function registerUser(username, email, password, password2, role) {
	try {
		const csrfResponse = await fetch(`${DJANGO_API_URL}/api/auth/get-csrf-token`, {
			method: 'GET',
			credentials: 'include',
		});
		if (!csrfResponse.ok) {
			return { success: false, error: 'Failed to fetch CSRF token.' };
		}
		const { csrfToken } = await csrfResponse.json();
		if (!csrfToken) {
			return { success: false, error: 'Missing security token. Please refresh.' };
		}

		const payload = { username, email, password, password2, role };
		const res = await fetch(`${DJANGO_API_URL}/api/auth/register/`, {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json',
				'X-CSRFToken': csrfToken,
			},
			credentials: 'include',
			body: JSON.stringify(payload),
		});

		// If backend redirects, update location immediately.
		if (res.redirected) {
			window.location.href = res.url;
			return { success: true };
		}

		const data = await res.json();
		if (!res.ok) {
			return { success: false, error: data.error || 'Registration failed.' };
		}

		auth.set({
			isAuthenticated: true,
			user: data.user,
			csrfToken,
			isLoading: false
		});

		return { success: true, user: data.user };
	} catch (error) {
		console.error('Registration request error:', error);
		return { success: false, error: 'An unexpected error occurred during registration.' };
	}
}


export async function loginUser(username, password) {
    try {
        // Get initial CSRF token
        const csrfResponse = await fetch(`${DJANGO_API_URL}/api/auth/get-csrf-token`, {
            method: 'GET',
            credentials: 'include',
        });
        if (!csrfResponse.ok) {
            return { success: false, error: 'Failed to fetch CSRF token.' };
        }
        const { csrfToken } = await csrfResponse.json();
        if (!csrfToken) {
            return { success: false, error: 'Missing security token. Please refresh.' };
        }

        const payload = { username, password };
        console.log('Login payload:', payload);
        
        const res = await fetch(`${DJANGO_API_URL}/api/auth/login/`, {
            method: 'POST',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken,
            },
            body: JSON.stringify(payload)
        });
        
        console.log('Login response:', res);

        // If backend redirected, update location immediately.
        if (res.redirected) {
            window.location.href = res.url;
            return { success: true };
        }

        const data = await res.json();
        if (!res.ok) {
            return { success: false, error: data.error || 'Login failed.' };
        }
		console.log("Login Data: ", data);
        // Use the CSRF token from the login response (it may have been rotated)
        const newCsrfToken = data.csrfToken || csrfToken;

        // If login was successful, update local auth store.
        auth.set({
            isAuthenticated: true,
            user: data.user,
            csrfToken: newCsrfToken,  // Use the token from login response
            isLoading: false
        });

        return { success: true, user: data.user, csrfToken: newCsrfToken };
    } catch (err) {
        console.error('Login request error:', err);
        return { success: false, error: 'An unexpected error occurred during login.' };
    }
}

export async function logoutUser() {
	try {
		// Step 1: Fetch CSRF token from backend
		const csrfResponse = await fetch(`${DJANGO_API_URL}/api/auth/get-csrf-token`, {
			method: 'GET',
			credentials: 'include',
		});

		if (!csrfResponse.ok) {
			console.warn('Could not fetch CSRF token for logout. Proceeding with client cleanup only.');
		}

		const { csrfToken } = csrfResponse.ok ? await csrfResponse.json() : { csrfToken: null };

		// Step 2: Attempt logout request if token is available
		if (csrfToken) {
			const response = await fetch(`${DJANGO_API_URL}/api/auth/logout/`, {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json',
					'X-CSRFToken': csrfToken,
				},
				credentials: 'include',
			});

			if (!response.ok) {
				console.error('Server-side logout failed.');
			}
		} else {
			console.warn('No CSRF token available — skipping secure logout request.');
		}
	} catch (error) {
		console.error('Logout request error:', error);
	}

	// Step 3: Always clear client-side auth state
	auth.set(initialAuthState);
	window.location.href = '/login';

	return { success: true };
}
