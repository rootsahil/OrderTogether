<script lang="ts">
  import { goto } from '$app/navigation';
  import { auth } from '$lib/stores/authStore';
  import { onMount } from 'svelte';

  // Client-side route protection
  onMount(() => {
    const unsubscribe = auth.subscribe(state => {
      // If the initial check is done and we are not authenticated, redirect.
      if (!state.isLoading && !state.isAuthenticated) {
        goto('/login');
      }
    });
    return unsubscribe;
  });
</script>

<div class="min-h-screen bg-gray-100">
  {#if $auth.user}
    <nav class="bg-white shadow-sm">
      <div class="max-w-4xl mx-auto px-4">
        <div class="flex justify-between items-center py-3">
          <h1 class="font-bold text-xl">Dashboard</h1>
          <button on:click={() => auth.logout()} class="text-sm font-medium text-indigo-600 hover:underline">Logout</button>
        </div>
      </div>
    </nav>
    <main class="max-w-4xl mx-auto px-4 py-8">
      <h2 class="text-2xl font-bold">Welcome, {$auth.user.username}!</h2>
      <p class="text-gray-600">Your role is: {$auth.user.role}</p>
    </main>
  {/if}
</div>