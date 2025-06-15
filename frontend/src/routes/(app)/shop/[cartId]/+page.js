/** @type {import('./$types').PageLoad} */
export function load({ params }) {
    // This function runs on the server and/or the client before the page is rendered.
    // It safely extracts the cartId from the URL parameters.
    console.log(`Loading data for cart: ${params.cartId}`);
    
    return {
        // This object is passed to your +page.svelte as the 'data' prop
        cartId: params.cartId
    };
}