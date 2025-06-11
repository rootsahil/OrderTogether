<svelte:head>
   <title>{title}</title>
</svelte:head>

<script>
    import '../styles.css';
    export let title = "Root Page";
</script>

<style>
    main {
      padding: 2rem;
      text-align: center;
    }
    nav {
      display: flex;
      gap: 2rem;
      margin-bottom: 2rem;
    }
    nav a {
      text-decoration: none;
      color: #333;
      font-weight: bold;
    }
    nav a:hover {
      color: #0070f3;
    }
</style>

<nav>
    <a href="/">Home</a>
    <a href="/catalogue">Products</a>
    <a href="/carts">Carts</a>
    <a href="/recipe-recommender">Recipes</a>
</nav>

<main>
    <h1>{title}</h1>
    <p>Visit <a href="https://svelte.dev/docs/kit">svelte.dev/docs/kit</a> to read the documentation</p>
</main>