<script>
    import ChatLog from './ChatLog.svelte';
    import { onMount } from 'svelte';
    import { basketId, cartId, userId } from '$lib/stores';
    import { baseURL } from "$lib/constants";
    
    export let title = "Smart Recipe Recommender";
    
    let userInput = "";
    let chatLog = [];
    let loading = false;
    let basketItems = [];
    let cartItems = [];
    let suggestedIngredients = [];
    let selectedIngredients = [];
    let showIngredientSelector = true;
    let loadingBasket = true;
    
    // Add missing variables for participant management
    let allParticipants = [];
    let otherParticipants = [];
    let userBasketItems = [];
    let otherUserItems = [];

    let selectedCuisine = "";
    let cuisineOptions = [
        { value: "", label: "Any Cuisine" },
        { value: "italian", label: "🇮🇹 Italian" },
        { value: "chinese", label: "🇨🇳 Chinese" },
        { value: "indian", label: "🇮🇳 Indian" },
        { value: "mexican", label: "🇲🇽 Mexican" },
        { value: "japanese", label: "🇯🇵 Japanese" },
        { value: "french", label: "🇫🇷 French" },
        { value: "thai", label: "🇹🇭 Thai" },
        { value: "greek", label: "🇬🇷 Greek" },
        { value: "korean", label: "🇰🇷 Korean" },
        { value: "spanish", label: "🇪🇸 Spanish" },
        { value: "middle-eastern", label: "🇱🇧 Middle Eastern" },
        { value: "british", label: "🇬🇧 British" },
        { value: "american", label: "🇺🇸 American" },
        { value: "vegetarian", label: "🌱 Vegetarian" },
        { value: "vegan", label: "🌿 Vegan" }
    ];
    
    // Reactive statement to filter other participants (excluding current user)
    $: {
        otherParticipants = allParticipants.filter((p) => p.id !== $basketId);
        console.log("Current otherParticipants:", otherParticipants);
    }
    
    // Apply discounts to cart items (from reference file pattern)
    $: cartItems = applyDiscountsToCartItems([
        ...userBasketItems,
        ...otherUserItems,
    ]);
    
    function applyDiscountsToCartItems(items) {
        // Add your discount logic here - for now return items as-is
        return items || [];
    }
    
    function updateParticipantData(discountedCartItems) {
    // Create a map of item IDs to their new discounted prices for easy lookup
    const discountedPriceMap = new Map();
    discountedCartItems.forEach((item) => {
      if (item.discounted_unit_price) {
        discountedPriceMap.set(item.id, item.discounted_unit_price);
      }
    });

    // Now, update the allParticipants array
    allParticipants = allParticipants.map((participant) => {
      let newTotal = 0;
      const updatedItems = participant.items.map((item) => {
        const discountedPrice = discountedPriceMap.get(item.id);

        // Create a copied item to avoid unintended side-effects if needed,
        // though direct mutation is fine here since we are recalculating the total.
        const updatedItem = { ...item };

        if (discountedPrice !== undefined) {
          // If a discount was applied, update the item
          updatedItem.discounted_unit_price = discountedPrice;
          newTotal += discountedPrice * item.quantity;
        } else {
          // Otherwise, use the original price for the total calculation
          newTotal += parseFloat(item.unit_price) * item.quantity;
        }
        return updatedItem;
      });

      // Return the updated participant object with the new items and total
      return {
        ...participant,
        items: updatedItems,
        total: newTotal,
      };
    });

    console.log("Updated allParticipants with discounts:", allParticipants);
  }
    // Create participant view (adapted from reference file)
    async function createParticipantView(basketIdParam) {
    try {
        // Fetch basket details to get the actual user name
        const basketResponse = await fetch(`${baseURL}/baskets/${basketIdParam}`);
        if (!basketResponse.ok) {
            throw new Error(`Failed to fetch basket details for ${basketIdParam}: ${basketResponse.status}`);
        }
        const basket = await basketResponse.json();
        const userName = basket.user; // Get the actual user name
        
        // Fetch basket items
        const itemsResponse = await fetch(`${baseURL}/baskets/${basketIdParam}/items`);
        if (!itemsResponse.ok) {
            throw new Error(`Failed to fetch basket items for ${basketIdParam}: ${itemsResponse.status}`);
        }
        const items = await itemsResponse.json();
        
        // Create participant object with actual user name
        const participant = {
            id: basketIdParam,
            name: userName, // Use the actual user name from basket details
            items: items || []
        };
        
        // Add to allParticipants if not already present
        const existingIndex = allParticipants.findIndex(p => p.id === basketIdParam);
        if (existingIndex >= 0) {
            allParticipants[existingIndex] = participant;
        } else {
            allParticipants.push(participant);
        }
        
        // Trigger reactivity
        allParticipants = [...allParticipants];
        return participant;
        
    } catch (error) {
        console.error(`Error creating participant view for basket ${basketIdParam}:`, error);
        
        // Fallback: create participant with placeholder name if API calls fail
        const fallbackParticipant = {
            id: basketIdParam,
            name: `User ${basketIdParam}`,
            items: []
        };
        
        const existingIndex = allParticipants.findIndex(p => p.id === basketIdParam);
        if (existingIndex >= 0) {
            allParticipants[existingIndex] = fallbackParticipant;
        } else {
            allParticipants.push(fallbackParticipant);
        }
        
        allParticipants = [...allParticipants];
        return fallbackParticipant;
    }
}
    
    // Fetch user's own basket
    async function fetchUserBasket() {
        try {
            if (!$basketId) return;
            const response = await fetch(`${baseURL}/baskets/${$basketId}/items`);
            if (!response.ok) {
                throw new Error(`Failed to fetch user basket: ${response.status}`);
            }
            userBasketItems = await response.json() || [];
            basketItems = [...userBasketItems]; // Keep compatibility with existing code
        } catch (error) {
            console.error('Error fetching user basket:', error);
            userBasketItems = [];
            basketItems = [];
        }
    }
    
    // Fetch shared cart data
    // Fixed fetchSharedCart function based on working example
async function fetchSharedCart() {
    console.log("Fetch shared cart");
    if (!$cartId) {
        otherUserItems = [];
        return;
    }
    
    try {
        // Fetch shared cart items
        const itemsResponse = await fetch(
            `${baseURL}/shared-carts/${$cartId}/items`
        );
        if (!itemsResponse.ok) {
            if (itemsResponse.status === 404) {
                console.warn(`Shared cart ${$cartId} not found - this might be expected if no shared cart exists yet`);
                otherUserItems = [];
                return;
            }
            throw new Error("Failed to fetch shared cart items");
        }
        
        // Filter out items from current user's basket (key difference!)
        otherUserItems = (await itemsResponse.json()).filter(
            (item) => item.basket != $basketId
        );
        console.log("Other user items cart:", otherUserItems);
        
        // Optionally fetch shared cart info (if you need it)
        try {
            const cartResponse = await fetch(`${baseURL}/shared-carts/${$cartId}/`);
            if (cartResponse.ok) {
                const sharedCartInfo = await cartResponse.json();
                console.log("Shared cart info:", sharedCartInfo);
                // You can store this in a variable if needed
            }
        } catch (err) {
            console.warn("Could not fetch shared cart info:", err);
            // Don't fail the whole function if cart info fetch fails
        }
        
        console.log('✅ Shared cart fetched successfully:', otherUserItems.length, 'items');
        
    } catch (err) {
        console.error("Error fetching shared cart:", err);
        otherUserItems = [];
        // Don't throw - handle gracefully like the original code
    }
}
    
    function getParticipantsWithIngredient(ingredientId) {
        if (!otherParticipants?.length) return [];
        return otherParticipants.filter((participant) =>
            participant.items?.some((item) => item.product?.id === ingredientId)
        );
    }

    function getTotalQuantityFromOthers(ingredientId) {
        if (!otherParticipants?.length) return 0;
        return otherParticipants.reduce((totalQty, participant) => {
            const itemInCart = participant.items?.find(
                (item) => item.product?.id === ingredientId
            );
            return totalQty + (itemInCart ? itemInCart.quantity : 0);
        }, 0);
    }
    
    // Updated fetchBasketData function with proper participant management
    async function fetchBasketData() {
        loadingBasket = true;
        try {
            // Get the list of all baskets to create participant views
            const basketData = await fetch(`${baseURL}/baskets/`);
            if (!basketData.ok) {
                throw new Error(`Failed to fetch baskets: ${basketData.status}`);
            }
            const baskets = await basketData.json();
            
            // Create promises for all data fetching
            const fetchPromises = [];
            
            // Add promise for user's own basket
            fetchPromises.push(fetchUserBasket());
            
            // Add promise for shared cart
            fetchPromises.push(fetchSharedCart());
            
            // Add promises for each participant's basket
            for (const basket of baskets) {
                fetchPromises.push(createParticipantView(basket.id));
            }
            
            // Wait for all fetches to complete
            await Promise.all(fetchPromises);
            
            // Update participant data and process ingredients
            updateParticipantData(cartItems);
            processSuggestedIngredients();
            
            console.log("✅ All participant data fetched successfully");
            
        } catch (error) {
            console.error('Error fetching basket data:', error);
            // Set default values on error
            basketItems = [];
            cartItems = [];
            allParticipants = [];
            otherParticipants = [];
        } finally {
            loadingBasket = false;
        }
    }
    
    function processSuggestedIngredients() {
        const allItems = [...basketItems, ...cartItems];
        const ingredientMap = new Map();
        
        allItems.forEach(item => {
            if (!item?.product) return; // Safety check
            
            const product = item.product;
            const productName = product.base_name || product.name;
            
            if (!productName) return; // Safety check
            
            // Calculate priority score
            let priorityScore = 0;
            let tags = [];
            
            // Higher priority for items with offers (multi-buy deals)
            if (product.offer) {
                priorityScore += 10;
                tags.push('Multi-buy Deal');
            }
            
            // Higher priority for items that can be shared (group-buy)
            if (item.can_share) {
                priorityScore += 8;
                tags.push('Group-buy Item');
            }
            
            // Higher priority for items with discounts applied
            if (item.discounted_unit_price && item.discounted_unit_price < parseFloat(item.unit_price || 0)) {
                priorityScore += 6;
                tags.push('Discounted');
            }
            
            // Higher priority for larger quantities (more likely to be shared)
            if (item.quantity > 2) {
                priorityScore += 4;
                tags.push('Large Quantity');
            }
            
            // Higher priority for items in shared cart vs personal basket
            if (cartItems.includes(item)) {
                priorityScore += 5;
                tags.push('In Shared Cart');
            }
            
            const ingredient = {
                id: product.id,
                name: productName,
                quantity: item.quantity || 0,
                unit: product.unit_label || 'pc',
                priorityScore,
                tags,
                offer: product.offer,
                canShare: item.can_share,
                originalPrice: parseFloat(item.unit_price || 0),
                discountedPrice: item.discounted_unit_price || parseFloat(item.unit_price || 0),
                isInSharedCart: cartItems.includes(item)
            };
            
            // If ingredient already exists, combine quantities and update priority
            const key = productName.toLowerCase();
            if (ingredientMap.has(key)) {
                const existing = ingredientMap.get(key);
                existing.quantity += item.quantity || 0;
                existing.priorityScore = Math.max(existing.priorityScore, priorityScore);
                existing.tags = [...new Set([...existing.tags, ...tags])];
            } else {
                ingredientMap.set(key, ingredient);
            }
        });
        
        // Convert to array and sort by priority score
        suggestedIngredients = Array.from(ingredientMap.values())
            .sort((a, b) => b.priorityScore - a.priorityScore);
    }
    
    function toggleIngredient(ingredient) {
        const index = selectedIngredients.findIndex(item => item.id === ingredient.id);
        if (index > -1) {
            selectedIngredients = selectedIngredients.filter((_, i) => i !== index);
        } else {
            selectedIngredients = [...selectedIngredients, ingredient];
        }
    }
    
    function formatQuantity(quantity, unit) {
        if (unit === 'kg' && quantity < 1) {
            return `${Math.round(quantity * 1000)}g`;
        }
        return `${Math.round(quantity)} ${unit}`;
    }
    
    function getPriorityLabel(score, ingredient) {
        const participants = getParticipantsWithIngredient(ingredient.id);
        
        if (participants.length > 0) {
            const count = participants.length;
            
            return { 
                text: `👥 ${count} other${count > 1 ? 's' : ''} buying`, 
                class: "priority-shared",
                participants: participants
            };
        }
        
        // No priority badge if no one else is buying
        return null;
    }
    
    // Create a reactive statement to precompute priority info for all ingredients
    $: ingredientPriorityMap = new Map(
        suggestedIngredients.map(ingredient => [
            ingredient.id,
            getPriorityLabel(ingredient.priorityScore, ingredient)
        ])
    );
    
    async function recommendRecipe(messages) {
        const res = await fetch('/recipe-recommender/api', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ messages })
        });
        return await res.json();
    }
    
    async function generateRecipeWithIngredients() {
    if (selectedIngredients.length === 0 && !userInput.trim()) {
        alert('Please select some ingredients from your basket or enter additional ingredients');
        return;
    }
    
    loading = true;
    
    // Prepare ingredient list
    let ingredientList = selectedIngredients.map(ing => 
        `${ing.name} (${formatQuantity(ing.quantity, ing.unit)})`
    ).join(', ');
    
    if (userInput.trim()) {
        ingredientList += ingredientList ? ', ' + userInput : userInput;
    }
    
    // Create enhanced prompt with cuisine theme
    const groupBuyItems = selectedIngredients.filter(ing => ing.canShare || ing.isInSharedCart);
    const multiByDealItems = selectedIngredients.filter(ing => ing.offer);
    
    let contextPrompt = `Generate a recipe using these ingredients: ${ingredientList}`;
    
    // Add cuisine preference to the prompt
    if (selectedCuisine) {
        contextPrompt += `\n\nCuisine Style: Please create a ${selectedCuisine} cuisine recipe.`;
    }
    
    if (groupBuyItems.length > 0) {
        contextPrompt += `\n\nNote: These ingredients are being bought as part of a group purchase with others: ${groupBuyItems.map(item => item.name).join(', ')}. Consider suggesting recipes that could be cooked together or shared with others.`;
    }
    
    if (multiByDealItems.length > 0) {
        contextPrompt += `\n\nThese ingredients have multi-buy deals: ${multiByDealItems.map(item => `${item.name} (${item.offer})`).join(', ')}. Consider recipes that make good use of these bulk quantities.`;
    }
    
    contextPrompt += `\n\nPlease provide:\n1. A complete recipe with instructions`;
    if (selectedCuisine) {
        contextPrompt += ` in ${selectedCuisine} style`;
    }
    contextPrompt += `\n2. If applicable, suggestions for cooking with others or meal prep ideas\n3. Tips for using bulk quantities efficiently`;
    
    // Include cuisine in the chat log display
    let displayMessage = `Selected ingredients: ${ingredientList}`;
    if (selectedCuisine) {
        displayMessage += `\nCuisine: ${cuisineOptions.find(c => c.value === selectedCuisine)?.label || selectedCuisine}`;
    }
    
    chatLog = [...chatLog, { role: "user", content: displayMessage }];
    
    try {
        const res = await recommendRecipe([...chatLog.slice(-3), { role: "user", content: contextPrompt }]);
        if (res.message) {
            chatLog = [...chatLog, res.message];
        } else {
            chatLog = [...chatLog, { role: "assistant", content: res.error || "Sorry, there was an error." }];
        }
    } catch (e) {
        chatLog = [...chatLog, { role: "assistant", content: "Sorry, there was an error generating the recipe." }];
    }
    
    userInput = "";
    loading = false;
    showIngredientSelector = false;
}
    
async function sendMessage() {
    if (!userInput.trim()) return;
    
    loading = true;
    let prompt = "Generate a recipe using the following ingredients: " + userInput;
    
    if (selectedCuisine) {
        prompt += ` in ${selectedCuisine} cuisine style`;
    }
    
    chatLog = [...chatLog, { role: "user", content: userInput }];
    
    try {
        const res = await recommendRecipe([...chatLog.slice(-3), { role: "user", content: prompt }]);
        if (res.message) {
            chatLog = [...chatLog, res.message];
        } else {
            chatLog = [...chatLog, { role: "assistant", content: res.error || "Sorry, there was an error." }];
        }
    } catch (e) {
        chatLog = [...chatLog, { role: "assistant", content: "Sorry, there was an error." }];
    }
    
    userInput = "";
    loading = false;
}
    
    function resetSelection() {
        selectedIngredients = [];
        selectedCuisine = "";
        showIngredientSelector = true;
        chatLog = [];
    }
    
    onMount(() => {
        fetchBasketData();
    });
</script>

<svelte:head>
    <title>{title}</title>
</svelte:head>

<main>
    <h1>{title}</h1>
    
    {#if loadingBasket}
        <div class="loading-basket">Loading your basket items...</div>
    {:else if showIngredientSelector}
        <div class="ingredient-selector">
            <div class="cuisine-selector">
                <h3>Choose Your Cuisine Style</h3>
                <select bind:value={selectedCuisine} class="cuisine-dropdown">
                    {#each cuisineOptions as option}
                        <option value={option.value}>{option.label}</option>
                    {/each}
                </select>
            </div>
            {#if suggestedIngredients.length > 0}
                <div class="ingredients-grid">
                    {#each suggestedIngredients as ingredient}
                        <div 
                            class="ingredient-card {selectedIngredients.includes(ingredient) ? 'selected' : ''}"
                            role="button"
                            tabindex="0"
                            on:click={() => toggleIngredient(ingredient)}
                            on:keydown={(e) => e.key === 'Enter' && toggleIngredient(ingredient)}
                        >
                            <div class="ingredient-header">
                                <h3>{ingredient.name}</h3>
                                <div class="priority-section">
                                    {#if ingredientPriorityMap.has(ingredient.id) && ingredientPriorityMap.get(ingredient.id)}
                                        {@const priorityInfo = ingredientPriorityMap.get(ingredient.id)}
                                        <div class="priority-badge {priorityInfo.class}">
                                            {priorityInfo.text}
                                        </div>
                                    {/if}
                                </div>
                            </div>
                            
                            <div class="ingredient-details">
                                <p class="quantity">{formatQuantity(ingredient.quantity, ingredient.unit)}</p>
                                
                                {#if getParticipantsWithIngredient(ingredient.id).length > 0}
                                    <div class="participants-section">
                                        <p class="participants-label">Others are buying this too:</p>
                                        {#each getParticipantsWithIngredient(ingredient.id) as participant}
                                            <div class="participant-row">
                                                <div class="w-6 h-6 rounded-full bg-blue-100 text-blue-800 flex items-center justify-center border-2 border-white font-bold text-xs">
                                                    {participant.name.charAt(0).toUpperCase()}
                                                </div>
                                                <span class="participant-name">{participant.name}</span>
                                            </div>
                                        {/each}
                                    </div>
                                {/if}
                                
                                {#if ingredient.discountedPrice < ingredient.originalPrice}
                                    <p class="price">
                                        <span class="original-price">£{ingredient.originalPrice.toFixed(2)}</span>
                                        <span class="discounted-price">£{ingredient.discountedPrice.toFixed(2)}</span>
                                    </p>
                                {/if}
                            </div>
                        </div>
                    {/each}
                </div>
                
                {#if selectedIngredients.length > 0}
                    <div class="selected-summary">
                        <h3>Selected Ingredients ({selectedIngredients.length})</h3>
                        <div class="selected-list">
                            {#each selectedIngredients as ingredient}
                                <span class="selected-ingredient">{ingredient.name}</span>
                            {/each}
                        </div>
                    </div>
                {/if}
            {:else}
                <p class="no-items">No items found in your basket or shared cart.</p>
            {/if}
            
            <div class="additional-ingredients">
                <h3>Add More Ingredients</h3>
                <input
                    type="text"
                    bind:value={userInput}
                    placeholder="Enter additional ingredients (e.g., salt, pepper, garlic)..."
                    disabled={loading}
                />
            </div>
            
            <div class="action-buttons">
                <button 
                    class="generate-recipe-btn"
                    on:click={generateRecipeWithIngredients}
                    disabled={loading || (selectedIngredients.length === 0 && !userInput.trim())}
                >
                    {loading ? 'Generating Recipe...' : 'Generate Smart Recipe'}
                </button>
            </div>
        </div>
    {:else}
        <div class="chatbox">
            <div class="chat-header">
                <button class="back-btn" on:click={resetSelection}>← Back to Ingredient Selection</button>
            </div>
            
            <ChatLog {chatLog} />
            
            <form on:submit|preventDefault={sendMessage}>
                <input
                    type="text"
                    bind:value={userInput}
                    placeholder="Ask follow-up questions or request recipe modifications..."
                    disabled={loading}
                    autocomplete="off"
                />
                <button type="submit" disabled={loading || !userInput.trim()}>Send</button>
            </form>
            
            {#if loading}
                <div class="loading">Thinking...</div>
            {/if}
        </div>
    {/if}
    
    <footer class="footer">
        Powered by Groq • Smart recipe recommendations based on your group purchases
    </footer>
</main>

<style>
    main {
        padding: 2rem;
        text-align: center;
        font-family: 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
        max-width: 1200px;
        margin: 0 auto;
    }
    
    .loading-basket {
        padding: 2rem;
        color: #666;
        font-size: 1.1rem;
    }
    
    .ingredient-selector {
        max-width: 100%;
        margin: 2rem auto;
        text-align: left;
    }
    
    .subtitle {
        color: #666;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .ingredients-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        gap: 1rem;
        margin-bottom: 2rem;
    }
    
    .ingredient-card {
        border: 2px solid #e0e0e0;
        border-radius: 12px;
        padding: 1rem;
        cursor: pointer;
        transition: all 0.3s ease;
        background: white;
    }
    
    .ingredient-card:hover {
        border-color: #1976d2;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    .ingredient-card.selected {
        border-color: #1976d2;
        background: #f3f8ff;
        box-shadow: 0 4px 12px rgba(25,118,210,0.2);
    }
    
    .ingredient-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }
    
    .ingredient-header h3 {
        margin: 0;
        color: #333;
        font-size: 1.1rem;
    }
    
    .priority-badge {
        padding: 0.4rem 0.8rem;
        border-radius: 16px;
        font-size: 0.75rem;
        font-weight: bold;
        color: white;
        white-space: nowrap;
        text-align: center;
        min-width: fit-content;
    }

    .priority-popular { 
        background: linear-gradient(135deg, #e91e63, #f06292);
        box-shadow: 0 2px 8px rgba(233, 30, 99, 0.3);
    }

    .priority-shared { 
        background: linear-gradient(135deg, #2196f3, #64b5f6);
        box-shadow: 0 2px 8px rgba(33, 150, 243, 0.3);
    }

    .priority-bulk { 
        background: linear-gradient(135deg, #ff9800, #ffb74d);
        box-shadow: 0 2px 8px rgba(255, 152, 0, 0.3);
    }

    .priority-good { 
        background: linear-gradient(135deg, #4caf50, #66bb6a);
        box-shadow: 0 2px 8px rgba(76, 175, 80, 0.3);
    }

    .priority-basic { 
        background: linear-gradient(135deg, #757575, #9e9e9e);
    }

    .priority-section {
        display: flex;
        flex-direction: column;
        align-items: flex-end;
        min-width: 120px;
    }

    .participants-section {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin: 0.75rem 0;
    }

    .participant-names {
        font-size: 0.85rem;
        color: #666;
        font-style: italic;
    }
    
    .ingredient-details {
        font-size: 0.9rem;
    }
    
    .quantity {
        font-weight: bold;
        color: #1976d2;
        margin: 0.5rem 0;
    }
    
    .tags {
        display: flex;
        flex-wrap: wrap;
        gap: 0.25rem;
        margin: 0.5rem 0;
    }
    
    .tag {
        background: #e3f2fd;
        color: #1976d2;
        padding: 0.2rem 0.5rem;
        border-radius: 8px;
        font-size: 0.75rem;
    }
    
    .offer {
        color: #f57c00;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    
    .price {
        margin: 0.5rem 0;
    }
    
    .original-price {
        text-decoration: line-through;
        color: #999;
        margin-right: 0.5rem;
    }
    
    .discounted-price {
        color: #4caf50;
        font-weight: bold;
    }
    
    .selected-summary {
        background: #f3f8ff;
        border: 1px solid #1976d2;
        border-radius: 8px;
        padding: 1rem;
        margin: 2rem 0;
    }
    
    .selected-summary h3 {
        margin-top: 0;
        color: #1976d2;
    }
    
    .selected-list {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    
    .selected-ingredient {
        background: #1976d2;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.9rem;
    }
    
    .additional-ingredients {
        margin: 2rem 0;
    }
    
    .additional-ingredients h3 {
        margin-bottom: 1rem;
        color: #333;
    }
    
    .additional-ingredients input {
        width: 100%;
        padding: 0.8rem;
        border: 1px solid #ddd;
        border-radius: 8px;
        font-size: 1rem;
    }
    
    .action-buttons {
        text-align: center;
        margin: 2rem 0;
    }
    
    .generate-recipe-btn {
        background: linear-gradient(135deg, #1976d2, #42a5f5);
        color: white;
        border: none;
        padding: 1rem 2rem;
        border-radius: 25px;
        font-size: 1.1rem;
        font-weight: bold;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .generate-recipe-btn:hover:not(:disabled) {
        background: linear-gradient(135deg, #1565c0, #1976d2);
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(25,118,210,0.3);
    }
    
    .generate-recipe-btn:disabled {
        background: #ccc;
        cursor: not-allowed;
        transform: none;
        box-shadow: none;
    }
    
    .chatbox {
        max-height: 70vh;
        max-width: 80%;
        margin: 2rem auto;
        background: #fafafa;
        border-radius: 16px;
        padding: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    
    .chat-header {
        margin-bottom: 1rem;
        text-align: left;
    }
    
    .back-btn {
        background: #f5f5f5;
        border: 1px solid #ddd;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        cursor: pointer;
        color: #666;
    }
    
    .back-btn:hover {
        background: #eee;
    }
    
    form {
        display: flex;
        gap: 0.5rem;
        margin-top: 1rem;
    }
    
    input[type="text"] {
        flex: 1;
        padding: 0.5rem;
        border-radius: 4px;
        border: 1px solid #ccc;
    }
    
    button {
        padding: 0.5rem 1rem;
        border-radius: 4px;
        border: none;
        background: #1976d2;
        color: white;
        cursor: pointer;
    }
    
    button:disabled {
        background: #aaa;
        cursor: not-allowed;
    }
    
    .loading {
        margin-top: 1rem;
        color: #888;
    }
    
    .footer {
        margin-top: 2rem;
        color: #888;
        font-size: 0.9rem;
        text-align: center;
    }
    
    .no-items {
        text-align: center;
        color: #666;
        font-style: italic;
        margin: 2rem 0;
    }

    .participant-avatars .flex {
        display: flex;
    }

    .participant-avatars .-space-x-1 > * + * {
        margin-left: -0.25rem;
    }

    .participant-avatars .w-6 {
        width: 1.5rem;
    }

    .participant-avatars .h-6 {
        height: 1.5rem;
    }

    .participant-avatars .rounded-full {
        border-radius: 50%;
    }

    .participant-avatars .bg-blue-100 {
        background-color: #dbeafe;
    }

    .participant-avatars .text-blue-800 {
        color: #1e40af;
    }

    .participant-avatars .bg-gray-100 {
        background-color: #f3f4f6;
    }

    .participant-avatars .text-gray-600 {
        color: #4b5563;
    }

    .participant-avatars .flex.items-center {
        display: flex;
        align-items: center;
    }

    .participant-avatars .justify-center {
        justify-content: center;
    }

    .participant-avatars .border-2 {
        border-width: 2px;
    }

    .participant-avatars .border-white {
        border-color: white;
    }

    .participant-avatars .font-bold {
        font-weight: bold;
    }

    .participant-avatars .text-xs {
        font-size: 0.75rem;
    }
    .cuisine-selector {
    margin: 2rem 0;
    text-align: center;
}

.cuisine-selector h3 {
    margin-bottom: 1rem;
    color: #333;
}

.cuisine-dropdown {
    width: 100%;
    max-width: 400px;
    padding: 0.8rem 1rem;
    border: 2px solid #e0e0e0;
    border-radius: 12px;
    font-size: 1rem;
    background: white;
    cursor: pointer;
    transition: border-color 0.3s ease;
}

.cuisine-dropdown:focus {
    outline: none;
    border-color: #1976d2;
    box-shadow: 0 0 0 3px rgba(25, 118, 210, 0.1);
}

.cuisine-dropdown option {
    padding: 0.5rem;
}
</style>