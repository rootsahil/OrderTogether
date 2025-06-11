<svelte:head>
   <title>{title}</title>
</svelte:head>

<script>
    export let title = "Items";
      // Sample products data - replace with API call to your backend
  // const sampleProducts = [
  //   {
  //     id: '1',
  //     base_name: 'Chicken Breast',
  //     unit_quantity: 500,
  //     unit_label: 'kg',
  //     category: 'Poultry',
  //     base_price: 12.99,
  //     offer: '3 for 2',
  //     image_url: 'https://images.unsplash.com/photo-1604503468506-a8da13d82791?w=300&h=200&fit=crop',
  //     is_active: true
  //   },
  //   {
  //     id: '2',
  //     base_name: 'Fresh Milk',
  //     unit_quantity: 1,
  //     unit_label: 'pc',
  //     category: 'Dairy',
  //     base_price: 3.49,
  //     offer: null,
  //     image_url: 'https://images.unsplash.com/photo-1550583724-b2692b85b150?w=300&h=200&fit=crop',
  //     is_active: true
  //   },
  //   {
  //     id: '3',
  //     base_name: 'Spinach',
  //     unit_quantity: 250,
  //     unit_label: 'kg',
  //     category: 'Greens',
  //     base_price: 2.99,
  //     offer: '4 for 3',
  //     image_url: 'https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=300&h=200&fit=crop',
  //     is_active: true
  //   },
  //   {
  //     id: '4',
  //     base_name: 'Bananas',
  //     unit_quantity: 1,
  //     unit_label: 'kg',
  //     category: 'Fruits',
  //     base_price: 1.99,
  //     offer: null,
  //     image_url: 'https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=300&h=200&fit=crop',
  //     is_active: true
  //   },
  //   {
  //     id: '5',
  //     base_name: 'Tomato Sauce',
  //     unit_quantity: 400,
  //     unit_label: 'kg',
  //     category: 'Sauces',
  //     base_price: 2.49,
  //     offer: '3 for 2',
  //     image_url: 'https://images.unsplash.com/photo-1546069901-eacef0df6022?w=300&h=200&fit=crop',
  //     is_active: true
  //   },
  //   {
  //     id: '6',
  //     base_name: 'Cheddar Cheese',
  //     unit_quantity: 200,
  //     unit_label: 'kg',
  //     category: 'Dairy',
  //     base_price: 4.99,
  //     offer: null,
  //     image_url: 'https://images.unsplash.com/photo-1486297678162-eb2a19b0a32d?w=300&h=200&fit=crop',
  //     is_active: true
  //   }
  // ];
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

