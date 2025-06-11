import { browser } from '$app/environment';
import { PUBLIC_API_BASE_URL } from '$env/static/public';

// Helper to get a cookie value by name
function getCookie(name: string): string | null {
  if (!browser) return null;
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop()?.split(';').shift() || null;
  return null;
}

async function apiRequest(method: string, endpoint: string, data?: object) {
  const headers = new Headers({
    'Content-Type': 'application/json'
  });

  // For methods that change data, we need the CSRF token
  if (['POST', 'PUT', 'DELETE'].includes(method)) {
    const csrfToken = getCookie('csrftoken');
    if (csrfToken) {
      headers.set('X-CSRFToken', csrfToken);
    }
  }

  const options: RequestInit = {
    method,
    headers,
    credentials: 'include', // <-- This is crucial for sending/receiving cookies
  };

  if (data) {
    options.body = JSON.stringify(data);
  }

  const response = await fetch(`${PUBLIC_API_BASE_URL}${endpoint}`, options);

  if (!response.ok) {
    // Try to parse error from DRF
    const errorData = await response.json().catch(() => ({ detail: 'An unknown error occurred.' }));
    throw new Error(errorData.detail || 'API request failed');
  }

  // Handle responses with no content (like logout)
  if (response.status === 204) {
    return null;
  }

  return response.json();
}

// Export specific methods for convenience
export const api = {
  get: (endpoint: string) => apiRequest('GET', endpoint),
  post: (endpoint: string, data: object) => apiRequest('POST', endpoint, data),
  put: (endpoint: string, data: object) => apiRequest('PUT', endpoint, data),
  delete: (endpoint: string) => apiRequest('DELETE', endpoint),
};

// A special function to call once to get the initial CSRF token
export async function initializeCsrf() {
    await api.get('/users/get-csrf-token/');
}