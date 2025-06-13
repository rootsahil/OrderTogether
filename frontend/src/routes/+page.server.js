import { redirect } from '@sveltejs/kit';

/** @type {import('./$types').PageServerLoad} */
export async function load({ parent }) {
    const { isAuthenticated } = await parent();

    if (isAuthenticated) {
        // If the user is logged in, they have no business being on the
        // homepage. Send them straight to their dashboard.
        throw redirect(303, '/dashboard');
    }
}