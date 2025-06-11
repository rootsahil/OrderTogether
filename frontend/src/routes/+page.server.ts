import { redirect } from '@sveltejs/kit';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ locals }) => {
	// In a real app, you'll get this from a cookie or session check
	const userIsLoggedIn = locals.user; // Assuming you set this in a hook

	if (userIsLoggedIn) {
		// If they are logged in, send them to the app.
		throw redirect(307, '/catalogue');
	}

	// If they are NOT logged in, send them to the welcome/register page.
	// This page also has a link to the login page.
	throw redirect(307, '/register');
};