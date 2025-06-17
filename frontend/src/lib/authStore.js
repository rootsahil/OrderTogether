// src/lib/authStore.js
import { writable } from 'svelte/store';
import { baseURL } from './constants';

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


/**
 * Check if user is still authenticated (for use after page reload)
 */
export async function checkAuthStatus() {
	try {
		const res = await fetch(`${baseURL}/api/auth/check-status/`, {
			credentials: 'include',
		});

		if (res.ok) {
			const data = await res.json();
			auth.update(current => ({
				...current,
				isAuthenticated: data.isAuthenticated || false,
				user: data.user || null,
				csrfToken: data.csrfToken || current.csrfToken,
				isLoading: false
			}));
			return data.isAuthenticated;
		}
	} catch (error) {
		console.error('Auth status check failed:', error);
	}

	// If check fails, assume not authenticated
	auth.update(current => ({
		...current,
		isAuthenticated: false,
		user: null,
		isLoading: false
	}));
	return false;
}


export async function registerUser(username, email, password, password2, role) {
	try {
		const csrfResponse = await fetch(`${baseURL}/api/auth/get-csrf-token`, {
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
		const res = await fetch(`${baseURL}/api/auth/register/`, {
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
		// Get CSRF token
		const csrfResponse = await fetch(`${baseURL}/api/auth/get-csrf-token`, {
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

		// Send login request
		const payload = { username, password };
		const res = await fetch(`${baseURL}/api/auth/login/`, {
			method: 'POST',
			credentials: 'include',
			headers: {
				'Content-Type': 'application/json',
				'X-CSRFToken': csrfToken,
			},
			body: JSON.stringify(payload)
		});

		console.log('Login response status:', res.status);

		// Parse response data ONCE
		const data = await res.json();
		console.log('Login response data:', data);

		// Handle unsuccessful response
		if (!res.ok) {
			return {
				success: false,
				error: data.error || data.message || 'Login failed.'
			};
		}

		// Handle successful response
		console.log('isAuthenticated:', data.isAuthenticated);

		// Update local auth store
		auth.set({
			isAuthenticated: data.isAuthenticated || true, // Use backend value or fallback
			user: data.user,
			csrfToken: data.csrfToken || csrfToken, // Use new token or keep existing
			isLoading: false
		});

		return {
			isAuthenticated: data.isAuthenticated,
			user: data.user,
			success: true,
		};

	} catch (err) {
		console.error('Login request error:', err);
		return {
			success: false,
			error: 'An unexpected error occurred during login.'
		};
	}
}


export async function logoutUser() {
	try {
		// Step 1: Fetch CSRF token from backend
		const csrfResponse = await fetch(`${baseURL}/api/auth/get-csrf-token`, {
			method: 'GET',
			credentials: 'include',
		});

		if (!csrfResponse.ok) {
			console.warn('Could not fetch CSRF token for logout. Proceeding with client cleanup only.');
		}

		const { csrfToken } = csrfResponse.ok ? await csrfResponse.json() : { csrfToken: null };

		// Step 2: Attempt logout request if token is available
		if (csrfToken) {
			const response = await fetch(`${baseURL}/api/auth/logout/`, {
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
