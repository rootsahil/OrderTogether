import { writable } from 'svelte/store';

export const userId   = writable(null);    // string or null
export const basketId = writable(null);    // string or null
export const acceptedSavings = writable(null);
export const cart = writable({});
export const baseURL = "http://localhost:8000";