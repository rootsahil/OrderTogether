// src/lib/authStore.js
import { writable } from 'svelte/store';
import { goto, invalidateAll } from '$app/navigation';
import { baseURL } from './constants';

export const DJANGO_API_URL = baseURL;

function getCookie(name) {
	let cookieValue = null;
	if (typeof document !== 'undefined' && document.cookie && document.cookie !== '') {
		const cookies = document.cookie.split(';');
		for (let i = 0; i < cookies.length; i++) {
			const cookie = cookies[i].trim();
			if (cookie.substring(0, name.length + 1) === name + '=') {
				cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
				break;
			}
		}
	}
	return cookieValue;
}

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

// Keep all your other functions (loginUser, logoutUser, registerUser) exactly as they were.
// I've just copied them below for completeness.

export async function loginUser(username, password) {
	// 🚫 no TS types here ⬇
	let currentCsrfToken;

	const unsubscribe = auth.subscribe((v) => {
		currentCsrfToken = v.csrfToken;
	});
	unsubscribe();

	if (!currentCsrfToken) currentCsrfToken = getCookie('csrftoken');

	if (!currentCsrfToken) {
		console.error('CSRF token not available for login.');
		return {
			success: false,
			error: 'A security token is missing. Please refresh the page and try again.'
		};
	}

	try {
		const res = await fetch(`${DJANGO_API_URL}/api/auth/login/`, {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json',
				'X-CSRFToken': currentCsrfToken
			},
			body: JSON.stringify({ username, password }),
			credentials: 'include'
		});

		const data = await res.json();

		if (!res.ok) {
			return {
				success: false,
				error: data.error || 'Login failed. Please check your credentials.'
			};
		}

		

		/* 1️⃣ update the store */
		auth.set({
			isAuthenticated: true,
			user: data.user,
			isLoading: false,
			csrfToken: getCookie('csrftoken')
		});

		/* 2️⃣ refresh every +load so parent() has fresh auth data */
		await invalidateAll();

		/* 3️⃣ navigate */
		window.location.href = '/dashboard'

		return { success: true };
	} catch (err) {
		console.error('Login request error:', err);
		return { success: false, error: 'An unexpected error occurred during login.' };
	}
}

export async function logoutUser() {
    let currentCsrfToken;
    const unsubscribe = auth.subscribe((value) => {
        currentCsrfToken = value.csrfToken;
    });
    unsubscribe();

    if (!currentCsrfToken) {
        currentCsrfToken = getCookie('csrftoken');
    }

    // If there's no token, we can't securely log out, but we can clear the client state.
    if (!currentCsrfToken) {
        auth.set(initialAuthState); // Reset to initial logged-out state
        window.location.href = '/login'; // Force a hard reload
        return { success: false, error: 'CSRF token not found, cleared client state.' };
    }

    try {
        const response = await fetch(`${DJANGO_API_URL}/api/auth/logout/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': currentCsrfToken
            },
            credentials: 'include'
        });

        // The logout on the server was successful, NOW we can clear the client state.
        if (response.ok) {
            auth.set(initialAuthState);
            
            // THIS IS THE FIX:
            // Replace `goto('/login')` with a full page reload.
            // This clears all cached data from the previous session.
            window.location.href = '/login'; 
            
            return { success: true };
        } else {
            // If the server failed, log it but still clear the client and redirect.
            console.error('Server-side logout failed.');
            auth.set(initialAuthState);
            window.location.href = '/login';
            return { success: false, error: 'Server logout failed.' };
        }

    } catch (error) {
        console.error('Logout request error:', error);
        // If there's a network error, still clear the client and redirect.
        auth.set(initialAuthState);
        window.location.href = '/login';
        return { success: false, error: 'An unexpected network error occurred during logout.' };
    }
}


export async function registerUser(username, email, password, password2, role) {
	let currentCsrfToken;
	const unsubscribe = auth.subscribe(value => {
		currentCsrfToken = value.csrfToken;
	});
	unsubscribe();

	if (!currentCsrfToken) {
		currentCsrfToken = getCookie('csrftoken');
	}

	if (!currentCsrfToken) {
		console.error('CSRF token not available for registration.');
		return { success: false, error: 'A security token is missing. Please refresh the page and try again.' };
	}

	try {
		const response = await fetch(`${DJANGO_API_URL}/api/auth/register/`, {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json',
				'X-CSRFToken': currentCsrfToken,
			},
			body: JSON.stringify({ username, email, password, password2, role }),
			credentials: 'include',
		});

		const data = await response.json();

		if (response.ok || response.status === 201) {
			auth.set({
				isAuthenticated: true,
				user: data.user,
				isLoading: false,
				csrfToken: getCookie('csrftoken'),
			});
			goto('/');
			return { success: true, user: data.user };
		} else {
			return { success: false, error: data.error || 'Registration failed.' };
		}
	} catch (error) {
		console.error('Registration request error:', error);
		if (error instanceof SyntaxError && error.message.includes("Unexpected token '<'")) {
			return { success: false, error: 'The server returned an unexpected error. Please try again later.'}
		}
		return { success: false, error: 'An unexpected network error occurred during registration.' };
	}
}