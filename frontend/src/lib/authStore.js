import { writable } from 'svelte/store';
import { goto } from '$app/navigation';
import { baseURL } from '$lib/constants';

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

export async function loginUser(username, password) {
    let currentCsrfToken;
    const unsubscribe = auth.subscribe((value) => {
        currentCsrfToken = value.csrfToken;
    });
    unsubscribe();

    if (!currentCsrfToken) {
        currentCsrfToken = getCookie('csrftoken');
    }

    if (!currentCsrfToken) {
        console.error('CSRF token not available for login.');
        return { success: false, error: 'A security token is missing. Please refresh the page and try again.' };
    }

    try {
        const response = await fetch(`${baseURL}/api/auth/login/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': currentCsrfToken
            },
            body: JSON.stringify({ username, password }),
            credentials: 'include'
        });

        const data = await response.json();

        if (response.ok) {
            auth.set({
                isAuthenticated: true,
                user: data.user,
                isLoading: false,
                csrfToken: getCookie('csrftoken')
            });
            goto('/catalogue');
            return { success: true };
        } else {
            return { success: false, error: data.error || 'Login failed. Please check your credentials.' };
        }
    } catch (error) {
        console.error('Login request error:', error);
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

    if (!currentCsrfToken) {
        console.error('CSRF token not available for logout.');
        return { success: false, error: 'A security token is missing for logout. Please refresh.' };
    }

    try {
        const response = await fetch(`${baseURL}/api/auth/logout/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': currentCsrfToken
            },
            credentials: 'include'
        });

        auth.set({
            isAuthenticated: false,
            user: null,
            isLoading: false,
            csrfToken: getCookie('csrftoken')
        });

        if (response.ok) {
            goto('/landing');
            return { success: true };
        } else {
            const data = await response.json();
            return { success: false, error: data.error || 'Logout failed on the server.' };
        }
    } catch (error) {
        console.error('Logout request error:', error);
        auth.set({ isAuthenticated: false, user: null, isLoading: false, csrfToken: getCookie('csrftoken') });
        goto('/');
        return { success: false, error: 'An unexpected error occurred during logout.' };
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
        const response = await fetch(`${baseURL}/api/auth/register/`, {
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
            goto('/catalogue');
            return { success: true, user: data.user };
        } else {
            return { success: false, error: data.error || 'Registration failed.' };
        }
    } catch (error) {
        console.error('Registration request error:', error);
        if (error instanceof SyntaxError && error.message.includes("Unexpected token '<'")) {
            return { success: false, error: 'The server returned an unexpected error. Please try again later.' }
        }
        return { success: false, error: 'An unexpected network error occurred during registration.' };
    }
}