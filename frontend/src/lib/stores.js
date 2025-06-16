import { writable } from 'svelte/store';

export const userId = writable(null);    // string or null
export const basketId = writable(null);    // string or null
export const acceptedSavings = writable([]);
export const cart = writable({});
export const cartId = writable(null); // string or null

export const sidebarIsVisible = writable(true); // controls sidebar visibility

export const loginRole = writable('STUDENT');