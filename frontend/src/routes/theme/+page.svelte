<script>
    import ThemeSelector from '$lib/components/ThemeSelector.svelte';
    import { auth } from '$lib/authStore';
  
    export let data;
  </script>
  
  {#if data.kitchen}
    <ThemeSelector kitchenId={data.kitchen.id} authToken={$auth.token} />
  {:else}
    <p>You are not in a kitchen. Please join or create one.</p>
  {/if}
  