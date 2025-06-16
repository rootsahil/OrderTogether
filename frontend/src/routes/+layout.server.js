import { DJANGO_API_URL } from '$lib/authStore.js';
import { redirect } from '@sveltejs/kit';

export async function load({ fetch, cookies, url }) {
    // only protect actual app routes, not /login or /register
    if (!["/login", "/register"].includes(url.pathname)) {
        const res = await fetch(`${DJANGO_API_URL}/api/auth/check-status/`, {
            method: "GET",
            credentials: "include"
        });
        if (res.status !== 200) {
            throw redirect(307, "/login");
        }
        const data = await res.json();
        return { auth: data };
    }
    return {};
}
