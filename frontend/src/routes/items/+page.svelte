<svelte:head>
   <title>{title}</title>
</svelte:head>

<script>
    export let title = "Items";
</script>

<style>
    main {
      padding: 2rem;
      text-align: center;
    }
</style>

<main>
    <h1>{title}</h1>
    <p>Show Items Here</p>
</main>

