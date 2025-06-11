<script lang="ts">
    import { goto } from '$app/navigation';
    import { auth } from '$lib/stores/authStore';
    import { onMount } from 'svelte';

    // When this page mounts, check the auth store.
    // If the user is already logged in, send them straight to the dashboard.
    onMount(() => {
        const unsubscribe = auth.subscribe(state => {
            if (!state.isLoading && state.isAuthenticated) {
                goto('/dashboard');
            }
        });
        return unsubscribe;
    });
</script>

<svelte:head>
  <title>Welcome</title>
</svelte:head>

<div class="min-h-screen flex items-center justify-center bg-gray-50">
  <div class="w-full max-w-sm text-center">
    <div class="bg-white p-8 rounded-2xl shadow-xl">
      <div class="text-5xl mb-5">🛒</div>
      <h1 class="text-2xl font-extrabold text-gray-900 mb-2">Order Together</h1>
      <p class="text-gray-500 mb-8">
        The best way to manage your kitchen's group orders.
      </p>
      <div class="space-y-3">
        <a href="/register" class="block w-full bg-indigo-600 text-white font-semibold py-3 rounded-lg shadow-md hover:bg-indigo-700 transition">
          Register
        </a>
        <a href="/login" class="block w-full bg-white text-indigo-600 font-semibold py-3 rounded-lg border border-gray-200 hover:bg-gray-100 transition">
          I have an account
        </a>
      </div>
    </div>
  </div>
</div>