import { DJANGO_API_URL } from '$lib/authStore.js';
import { redirect } from '@sveltejs/kit';

/** @type {import('./$types').PageServerLoad} */
export async function load({ fetch, parent, request }) {
	// This is the crucial first step: get the user from the parent layout.
	const { isAuthenticated, user } = await parent();

	// If the user is not logged in, they see nothing special.
	if (!isAuthenticated) {
		return {
			status: 'guest'
		};
	}

	// Fatima's case: She is a KITCHEN_ADMIN
	if (user.role === 'KITCHEN_ADMIN') {
		// Fetch the list of kitchens this admin manages.
		// Note: You must create this API endpoint in your Django backend!
		const response = await fetch(`${DJANGO_API_URL}/api/kitchens/managed/`, {
			headers: { 'Cookie': request.headers.get('Cookie') || '' }
		});

		if (response.ok) {
			const managedKitchens = await response.json();
			return {
				status: 'admin',
				kitchens: managedKitchens
			};
		}
	}

	// Sahil's case: He is a KITCHEN_MEMBER
	if (user.role === 'KITCHEN_MEMBER') {
		// Check which kitchen this member belongs to.
		// Note: You must create this API endpoint in your Django backend!
		const response = await fetch(`${DJANGO_API_URL}/api/kitchens/member-of/`, {
			headers: { 'Cookie': request.headers.get('Cookie') || '' }
		});

		if (response.ok) {
			// If the user is in a kitchen, redirect them straight to its page.
			const memberKitchen = await response.json();
			throw redirect(303, `/kitchens/${memberKitchen.id}`);
		}

		if (response.status === 404) {
			// If the API returns 404, it means they are not in a kitchen yet.
			return { status: 'member_no_kitchen' };
		}
	}

	// Fallback for any other case
	return { status: 'authenticated' };
}