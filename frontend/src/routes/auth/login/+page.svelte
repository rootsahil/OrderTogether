<script lang="ts">
  import { auth } from '$lib/stores/authStore';
  
  let username = '';
  let password = '';
  let error: string | null = null;

  async function handleSubmit() {
    error = null;
    try {
      await auth.login(username, password);
    } catch (e: any) {
      error = e.message;
    }
  }
</script>

<div class="min-h-screen flex items-center justify-center bg-gray-50">
  <div class="w-full max-w-sm">
    <div class="bg-white p-8 rounded-2xl shadow-xl text-center">
      <h2 class="text-2xl font-bold text-gray-900 mb-6">Log In</h2>
      <form on:submit|preventDefault={handleSubmit} class="space-y-4">
        <input bind:value={username} type="text" placeholder="Username" required class="w-full px-4 py-3 border rounded-lg" />
        <input bind:value={password} type="password" placeholder="Password" required class="w-full px-4 py-3 border rounded-lg" />
        {#if error}<p class="text-red-500 text-sm">{error}</p>{/if}
        <button type="submit" class="w-full bg-indigo-600 text-white font-semibold py-3 rounded-lg !mt-6">Log In</button>
      </form>
    </div>
  </div>
</div>