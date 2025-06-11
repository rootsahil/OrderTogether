import { writable } from 'svelte/store';
import { goto } from '$app/navigation';
import { api } from '$lib/utils/api'; // We will create this next

interface AuthState {
  isAuthenticated: boolean;
  user: App.User | null;
  isLoading: boolean;
}

function createAuthStore() {
  const { subscribe, set, update } = writable<AuthState>({
    isAuthenticated: false,
    user: null,
    isLoading: true, // Start in loading state
  });

  return {
    subscribe,
    
    checkStatus: async () => {
      try {
        const { user } = await api.get('/users/check-status/');
        set({ isAuthenticated: true, user, isLoading: false });
      } catch (error) {
        set({ isAuthenticated: false, user: null, isLoading: false });
      }
    },

    login: async (username, password) => {
      try {
        const { user } = await api.post('/users/login/', { username, password });
        set({ isAuthenticated: true, user, isLoading: false });
        goto('/dashboard');
      } catch (error) {
        console.error('Login failed:', error);
        // You can handle error display here
        throw error;
      }
    },
    
    register: async (username, email, password, role) => {
        await api.post('/users/register/', { username, email, password, role });
        // After successful registration, send them to the login page
        goto('/login');
    },

    logout: async () => {
      await api.post('/users/logout/');
      set({ isAuthenticated: false, user: null, isLoading: false });
      goto('/login');
    }
  };
}

export const auth = createAuthStore();