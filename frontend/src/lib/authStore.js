// src/lib/authStore.js
import { writable } from 'svelte/store';
import { goto, invalidateAll } from '$app/navigation';
import { baseURL } from './constants';
import { getCookie } from '$lib/utils';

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
		// Step 1: Get CSRF token from backend
		const csrfResponse = await fetch(`${DJANGO_API_URL}/api/auth/get-csrf-token`, {
			method: 'GET',
			credentials: 'include', // Important: includes cookies (if any) from Heroku domain
		});

		if (!csrfResponse.ok) {
			console.error('Failed to fetch CSRF token.');
			return {
				success: false,
				error: 'Could not establish secure communication. Please try again later.',
			};
		}

		const { csrfToken } = await csrfResponse.json();

		if (!csrfToken) {
			console.error('CSRF token not received in response.');
			return {
				success: false,
				error: 'A security token is missing. Please refresh the page and try again.',
			};
		}

		// Step 2: Register user
		const response = await fetch(`${DJANGO_API_URL}/api/auth/register/`, {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json',
				'X-CSRFToken': csrfToken,
			},
			credentials: 'include',
			body: JSON.stringify({ username, email, password, password2, role }),
		});

		const data = await response.json();

		if (response.ok || response.status === 201) {
			auth.set({
				isAuthenticated: true,
				user: data.user,
				isLoading: false,
				csrfToken: csrfToken, // save it for later use if needed
			});
			goto('/');
			return { success: true, user: data.user };
		} else {
			return {
				success: false,
				error: data.error || 'Registration failed.',
			};
		}
	} catch (error) {
		console.error('Registration request error:', error);
		if (error instanceof SyntaxError && error.message.includes("Unexpected token '<'")) {
			return {
				success: false,
				error: 'The server returned an unexpected error. Please try again later.',
			};
		}
		return {
			success: false,
			error: 'An unexpected network error occurred during registration.',
		};
	}
}


export async function loginUser(username, password) {
	try {
		// Step 1: Get CSRF token from backend
		const csrfResponse = await fetch(`${DJANGO_API_URL}/api/auth/get-csrf-token`, {
			method: 'GET',
			credentials: 'include',
		});

		if (!csrfResponse.ok) {
			console.error('Failed to fetch CSRF token.');
			return {
				success: false,
				error: 'Could not establish secure communication. Please try again later.',
			};
		}

		const { csrfToken } = await csrfResponse.json();

		if (!csrfToken) {
			console.error('CSRF token not received in response.');
			return {
				success: false,
				error: 'A security token is missing. Please refresh the page and try again.',
			};
		}

		// Step 2: Attempt login
		const res = await fetch(`${DJANGO_API_URL}/api/auth/login/`, {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json',
				'X-CSRFToken': csrfToken,
			},
			body: JSON.stringify({ username, password }),
			credentials: 'include',
		});

		const data = await res.json();

		if (!res.ok) {
			return {
				success: false,
				error: data.error || 'Login failed. Please check your credentials.',
			};
		}

		// Step 3: Update auth store
		auth.set({
			isAuthenticated: true,
			user: data.user,
			isLoading: false,
			csrfToken: csrfToken,
		});

		// Step 4: Refresh any +load functions
		await invalidateAll();

		// Step 5: Navigate
		window.location.href = '/dashboard';

		return { success: true };
	} catch (err) {
		console.error('Login request error:', err);
		return {
			success: false,
			error: 'An unexpected error occurred during login.',
		};
	}
}


export async function logoutUser() {
	try {
		// Step 1: Fetch CSRF token from backend
		const csrfResponse = await fetch(`${DJANGO_API_URL}/api/auth/get-csrf-token/`, {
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
