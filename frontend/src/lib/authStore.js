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

/** @type {RequestInit} */
const fetchOptions = {
	headers: { "Content-Type": "application/json" },
	credentials: "include"
};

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

/*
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
*/

export async function registerUser(username, email, password) {
	const res = await fetch(`${DJANGO_API_URL}/api/auth/register/`, {
		method: "POST",
		headers: { "Content-Type": "application/json" },
		body: JSON.stringify({ username, email, password })
	});
	const data = await res.json();
	if (res.ok) {
		localStorage.setItem("access", data.access);
		localStorage.setItem("refresh", data.refresh);
	} else {
		console.error(data);
	}
}

/*
export async function loginUser(username, password) {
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

		const payload = { username, password };
		const res = await fetch(`${DJANGO_API_URL}/api/auth/login/`, {
			method: 'POST',
			credentials: 'include',
			headers: {
				'Content-Type': 'application/json',
				'X-CSRFToken': csrfToken,
			},
			body: JSON.stringify(payload)
		});

		// If backend redirected, update location immediately.
		if (res.redirected) {
			window.location.href = res.url;
			return { success: true };
		}

		const data = await res.json();
		if (!res.ok) {
			return { success: false, error: data.error || 'Login failed.' };
		}

		// If login was successful, update local auth store.
		auth.set({
			isAuthenticated: true,
			user: data.user,
			csrfToken: data.csrfToken,
			isLoading: false
		});

		return { success: true, user: data.user };
	} catch (err) {
		console.error('Login request error:', err);
		return { success: false, error: 'An unexpected error occurred during login.' };
	}
}
*/

export async function loginUser(username, password) {
	const res = await fetch(`${DJANGO_API_URL}/api/auth/login/`, {
		...fetchOptions,
		method: "POST",
		body: JSON.stringify({ username, password })
	});
	const data = await res.json();
	if (res.ok && data.success) {
		// now cookie is set, fetch user profile
		const profileRes = await fetch(`${DJANGO_API_URL}/api/auth/check-status/`, {
			...fetchOptions, 
			method: "GET"
		});
		const profileData = await profileRes.json();
		auth.set({ isAuthenticated: true, user: profileData.user, csrfToken: null, isLoading: false });
		return { success: true };
	} else {
		return { success: false, error: data.detail || "Login failed" };
	}
}


export async function logoutUser() {
	await fetch(`${DJANGO_API_URL}/api/auth/logout/`, {
		...fetchOptions,
		method: "POST"
	});
	auth.set(initialAuthState);
}
