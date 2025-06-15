// src/routes/theme/+page.server.js
import { redirect } from '@sveltejs/kit';

export async function load({ cookies, fetch }) {
    console.log('🚀 Load function started');
    console.log('🍪 All cookies:', cookies.getAll());
    
    // Check for auth token - you're using sessionid, not auth-token
    const token = cookies.get('sessionid'); // Changed from 'auth-token' to 'sessionid'
    console.log('🔑 Token found:', token ? 'Yes' : 'No');
    
    if (!token) {
        console.log('❌ No token, redirecting to login');
        throw redirect(302, '/login');
    }
    
    // For now, return fake data to test the component
    console.log('🧪 Returning test kitchen data');
    const kitchen = {
        id: 'test-kitchen-123',
        name: 'Test Kitchen'
    };
    
    return {
        kitchen,
        user: null  // Fixed: removed comment from object
    };
}