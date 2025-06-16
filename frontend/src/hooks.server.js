import { baseURL } from '$lib/constants';

/** @type {import('@sveltejs/kit').HandleFetch} */
export async function handleFetch({ request, fetch }) {
    // If the request URL matches your backend URL, append cookies if available.
    if (request.url.startsWith(baseURL)) {
        // Optionally, add or modify the request headers here.
        const cookie = request.headers.get('cookie');
        if (cookie) {
            request.headers.set('cookie', cookie);
        }
    }
    return fetch(request);
}