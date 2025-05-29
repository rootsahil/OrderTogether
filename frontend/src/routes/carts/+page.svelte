<svelte:head>
   <title>{title}</title>
</svelte:head>

<script>
    export let title = "Carts";
</script>

<style>
    main {
      padding: 2rem;
      text-align: center;
    }
</style>

<main>
    <h1>{title}</h1>
    <p>Show Carts Here</p>
</main>

