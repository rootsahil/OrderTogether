import { redirect } from '@sveltejs/kit';

/** @type {import('./$types').PageServerLoad} */
export async function load({ parent }) {
    const { isAuthenticated } = await parent();

    console.log('isAuthenticated:', isAuthenticated);

    if (isAuthenticated) {
        // If the user is logged in, redirect to their dashboard.
        throw redirect(303, '/dashboard');
    } else {
        // If the user is not logged in, redirect to the login page.
        throw redirect(303, '/login');
    }
}