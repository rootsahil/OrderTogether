<!-- AvatarRow.svelte -->
<script>
  export let users = [];

  function colorFor(name) {
    let hash = 0;
    for (let i = 0; i < name.length; i++) {
      hash = name.charCodeAt(i) + ((hash << 5) - hash);
    }
    const hue = Math.abs(hash) % 360;
    return `hsl(${hue}, 80%, 80%)`;
  }
</script>

<div class="top-3 right-3 flex -space-x-2">
    {#each users.slice(0, 2) as u}
        <div
        class="w-8 h-8 rounded-full border-2 border-white
                flex items-center justify-center
                text-sm font-medium text-gray-800"
        title={u.username}
        style="background-color: {colorFor(u.username)}"
        >
        {u.username.charAt(0).toUpperCase()}
        </div>
    {/each}

    {#if users.length > 2}
        <div
        class="w-8 h-8 rounded-full border-2 border-white
                flex items-center justify-center
                text-sm font-medium text-gray-800 bg-gray-400"
        title="+{users.length - 2} more"
        >
        +{users.length - 2}
        </div>
    {/if}
</div>
    