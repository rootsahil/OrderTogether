import { writable } from 'svelte/store';

export const userId   = writable(null);    // string or null
export const shoppingListId = writable(null);    // string or null
export const acceptedSavings = writable([]);
export const cart = writable({});
export const cartId = writable({});
