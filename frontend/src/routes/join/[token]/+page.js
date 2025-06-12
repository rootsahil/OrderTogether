import { baseURL } from '$lib/constants';
import { error } from '@sveltejs/kit';

/** @type {import('./$types').PageLoad} */
export async function load({ fetch, params }) {
    const inviteToken = params.token;
    try {
        const response = await fetch(`${baseURL}/api/kitchens/invites/${inviteToken}/`);
        if (response.status === 404) throw error(404, 'This invitation link is invalid or has expired.');
        if (!response.ok) throw new Error('Could not validate invitation.');
        
        const inviteDetails = await response.json();
        // Pass the invite details (which includes the nested kitchen object) to the page
        return { invite: inviteDetails };
    } catch (err) {
        throw error(500, err.message);
    }
}