<svelte:head>
   <title>{title}</title>
</svelte:head>

<script>
    export let title = "Root Page";
</script>

<style>
    main {
      padding: 2rem;
      text-align: center;
    }
</style>

<main>
    <h1>{title}</h1>
    <p>Visit <a href="https://svelte.dev/docs/kit">svelte.dev/docs/kit</a> to read the documentation</p>
</main>

