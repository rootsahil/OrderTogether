<script>
  import "../app.css";
  import { auth } from '$lib/stores/authStore';
</script>

{#if $auth.isLoading}
  <div class="min-h-screen flex items-center justify-center">
    <p>Loading...</p>
  </div>
{:else}
  <slot />
{/if}