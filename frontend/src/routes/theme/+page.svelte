<script>
    import { onMount } from 'svelte';
    import { DJANGO_API_URL } from "$lib/authStore.js";
    
    // Props - pass these from parent component
    export let kitchenId = null; // Kitchen UUID
    export let authToken = null; // Auth token for API calls
    
    let themes = [];
    let currentTheme = null; // The theme currently set for the kitchen
    let wheelElement;
    let isSpinning = false;
    let selectedTheme = null; // Theme selected by wheel spin
    let rotation = 0;
    let isLoading = true;
    let error = null;
    let isUpdating = false;
    
    const segmentAngle = 360 / 8; // Will be updated when themes are loaded
    const radius = 220;
    const centerX = 250;
    const centerY = 250;
    
    onMount(async () => {
        await loadThemes();
        await loadCurrentTheme();
        isLoading = false;
    });
    
    async function loadThemes() {
        try {
            const response = await fetch(`${DJANGO_API_URL}/api/kitchens/themes/`, {
                headers: {
                    'Authorization': `Bearer ${authToken}`,
                    'Content-Type': 'application/json'
                }
            });
            
            if (!response.ok) {
                throw new Error('Failed to load themes');
            }
            
            themes = await response.json();
        } catch (err) {
            error = 'Failed to load themes';
            console.error('Error loading themes:', err);
            // Fallback to mock data if API fails
            themes = [
                { id: '1', name: 'Chinese', emoji: '🥢', color: '#e74c3c' },
                { id: '2', name: 'Italian', emoji: '🍝', color: '#3498db' },
                { id: '3', name: 'Mexican', emoji: '🌮', color: '#f39c12' },
                { id: '4', name: 'Japanese', emoji: '🍣', color: '#9b59b6' },
                { id: '5', name: 'Indian', emoji: '🍛', color: '#e67e22' },
                { id: '6', name: 'French', emoji: '🥖', color: '#2ecc71' },
                { id: '7', name: 'Thai', emoji: '🍜', color: '#1abc9c' },
                { id: '8', name: 'Greek', emoji: '🥗', color: '#34495e' }
            ];
        }
    }
    
    async function loadCurrentTheme() {
        if (!kitchenId) return;
        
        try {
            console.log('Auth token:', authToken);
            const response = await fetch(`${DJANGO_API_URL}/api/kitchens/themes/`, {
                headers: {
                    'Authorization': `Bearer ${authToken}`,
                    'Content-Type': 'application/json'
                }
            });
            
            if (response.ok) {
                const data = await response.json();
                currentTheme = data.theme || data; // Handle both formats
            }
        } catch (err) {
            console.error('Error loading current theme:', err);
        }
    }
    
    async function updateKitchenTheme(theme) {
        if (!kitchenId) return;
        
        isUpdating = true;
        try {
            const response = await fetch(`${DJANGO_API_URL}/api/kitchens/kitchens/${kitchenId}/theme/`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${authToken}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ theme_id: theme.id })
            });
            
            if (response.ok) {
                const data = await response.json();
                currentTheme = data.theme || theme;
                return true;
            } else {
                const errorData = await response.json();
                error = errorData.error || 'Failed to update theme';
                return false;
            }
        } catch (err) {
            error = 'Failed to update theme';
            console.error('Error updating theme:', err);
            return false;
        } finally {
            isUpdating = false;
        }
    }
    
    function spinWheel() {
        if (isSpinning || themes.length === 0) return;
        
        isSpinning = true;
        selectedTheme = null;
        error = null;
        
        // Random spins between 5-10 full rotations plus random angle
        const minSpins = 5;
        const maxSpins = 10;
        const spins = Math.random() * (maxSpins - minSpins) + minSpins;
        const randomAngle = Math.random() * 360;
        
        rotation += spins * 360 + randomAngle;
        
        // Calculate which segment we landed on
        const currentSegmentAngle = 360 / themes.length;
        const normalizedAngle = (360 - (rotation % 360)) % 360;
        const segmentIndex = Math.floor(normalizedAngle / currentSegmentAngle);
        
        setTimeout(() => {
            selectedTheme = themes[segmentIndex];
            isSpinning = false;
        }, 3000); // Match animation duration
    }
    
    async function confirmThemeSelection() {
        if (!selectedTheme) return;
        
        const success = await updateKitchenTheme(selectedTheme);
        if (success) {
            selectedTheme = null; // Clear the selection since it's now the current theme
        }
    }
    
    function cancelSelection() {
        selectedTheme = null;
    }
    
    // Create SVG path for pie slice
    function createPath(index) {
        const currentSegmentAngle = 360 / themes.length;
        const startAngle = (index * currentSegmentAngle - 90) * (Math.PI / 180);
        const endAngle = ((index + 1) * currentSegmentAngle - 90) * (Math.PI / 180);
        
        const x1 = centerX + radius * Math.cos(startAngle);
        const y1 = centerY + radius * Math.sin(startAngle);
        const x2 = centerX + radius * Math.cos(endAngle);
        const y2 = centerY + radius * Math.sin(endAngle);
        
        const largeArcFlag = currentSegmentAngle > 180 ? 1 : 0;
        
        return `M ${centerX} ${centerY} L ${x1} ${y1} A ${radius} ${radius} 0 ${largeArcFlag} 1 ${x2} ${y2} Z`;
    }
    
    // Get text position for each segment
    function getTextPosition(index) {
        const currentSegmentAngle = 360 / themes.length;
        const angle = (index * currentSegmentAngle + currentSegmentAngle / 2 - 90) * (Math.PI / 180);
        const textRadius = radius * 0.7;
        const x = centerX + textRadius * Math.cos(angle);
        const y = centerY + textRadius * Math.sin(angle);
        return { x, y };
    }
</script>

<div class="container">
    <h1>🎰 Kitchen Theme Selector</h1>
    
    {#if isLoading}
        <div class="loading">
            <div class="spinner"></div>
            <p>Loading themes...</p>
        </div>
    {:else if error}
        <div class="error-message">
            <p>⚠️ {error}</p>
            <button on:click={() => { error = null; loadThemes(); }}>Retry</button>
        </div>
    {:else}
        <!-- Current Theme Display -->
        {#if currentTheme}
            <div class="current-theme" style="border-color: {currentTheme.color}">
                <h2>🏠 Current Kitchen Theme:</h2>
                <div class="theme-display">
                    <span class="theme-emoji">{currentTheme.emoji}</span>
                    <span class="theme-name" style="color: {currentTheme.color}">{currentTheme.name}</span>
                </div>
                <p class="theme-subtitle">Spin the wheel to change your kitchen's theme!</p>
            </div>
        {:else}
            <div class="no-theme">
                <h2>🎯 No Theme Set</h2>
                <p>Spin the wheel to choose your kitchen's first theme!</p>
            </div>
        {/if}
        
        <div class="wheel-container">
            <!-- Wheel pointer -->
            <div class="pointer">▼</div>
            
            <!-- SVG Spin wheel -->
            <svg 
                class="wheel" 
                bind:this={wheelElement}
                style="transform: rotate({rotation}deg)"
                class:spinning={isSpinning}
                width="500" 
                height="500" 
                viewBox="0 0 500 500"
            >
                {#each themes as theme, index}
                    <g>
                        <!-- Pie slice -->
                        <path
                            d={createPath(index)}
                            fill={theme.color}
                            stroke="#fff"
                            stroke-width="2"
                        />
                        
                        <!-- Text and emoji -->
                        <g transform="translate({getTextPosition(index).x}, {getTextPosition(index).y})">
                            <text
                                class="emoji-text"
                                text-anchor="middle"
                                dominant-baseline="central"
                                y="-12"
                            >
                                {theme.emoji}
                            </text>
                            <text
                                class="name-text"
                                text-anchor="middle"
                                dominant-baseline="central"
                                y="8"
                                fill="white"
                            >
                                {theme.name}
                            </text>
                        </g>
                    </g>
                {/each}
                
                <!-- Center circle -->
                <circle
                    cx={centerX}
                    cy={centerY}
                    r="40"
                    fill="#2c3e50"
                    stroke="#fff"
                    stroke-width="4"
                />
            </svg>
        </div>
        
        <button 
            class="spin-button" 
            on:click={spinWheel} 
            disabled={isSpinning || isUpdating}
            class:spinning={isSpinning}
        >
            {#if isSpinning}
                Spinning...
            {:else if isUpdating}
                Updating...
            {:else}
                🎲 Spin the Wheel!
            {/if}
        </button>
        
        <!-- Selected Theme Confirmation -->
        {#if selectedTheme}
            <div class="result" style="border-color: {selectedTheme.color}">
                <h2>🎉 Wheel Selected:</h2>
                <div class="selected-theme">
                    <span class="selected-emoji">{selectedTheme.emoji}</span>
                    <span class="selected-name" style="color: {selectedTheme.color}">{selectedTheme.name}</span>
                </div>
                
                <div class="action-buttons">
                    <button 
                        class="confirm-button" 
                        on:click={confirmThemeSelection}
                        disabled={isUpdating}
                        style="background-color: {selectedTheme.color}"
                    >
                        {isUpdating ? 'Updating...' : '✅ Set as Kitchen Theme'}
                    </button>
                    <button class="cancel-button" on:click={cancelSelection} disabled={isUpdating}>
                        ❌ Cancel
                    </button>
                </div>
            </div>
        {/if}
    {/if}
</div>

<style>
    .container {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 2rem;
        font-family: 'Arial', sans-serif;
        min-height: 100vh;
        color: #333;
    }
    
    h1 {
        margin-bottom: 2rem;
        font-size: 2.5rem;
        text-align: center;
    }
    
    .loading {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 1rem;
        padding: 2rem;
    }
    
    .spinner {
        width: 40px;
        height: 40px;
        border: 4px solid #f3f3f3;
        border-top: 4px solid #3498db;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    .error-message {
        background: #ffe6e6;
        border: 2px solid #ff4444;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        color: #d63031;
    }
    
    .error-message button {
        background: #ff4444;
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        cursor: pointer;
        margin-top: 0.5rem;
    }
    
    .current-theme, .no-theme {
        text-align: center;
        padding: 1.5rem;
        background: rgba(255,255,255,0.9);
        border-radius: 15px;
        border: 3px solid #ddd;
        margin-bottom: 2rem;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    .current-theme {
        border: 3px solid;
    }
    
    .current-theme h2, .no-theme h2 {
        margin: 0 0 1rem 0;
        font-size: 1.5rem;
    }
    
    .theme-display {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
        margin-bottom: 0.5rem;
    }
    
    .theme-emoji {
        font-size: 2.5rem;
    }
    
    .theme-name {
        font-size: 2rem;
        font-weight: bold;
    }
    
    .theme-subtitle {
        font-size: 1rem;
        color: #666;
        margin: 0;
    }
    
    .wheel-container {
        position: relative;
        margin-bottom: 2rem;
    }
    
    .pointer {
        position: absolute;
        top: -20px;
        left: 50%;
        transform: translateX(-50%);
        font-size: 2rem;
        z-index: 10;
        color: #333;
    }
    
    .wheel {
        border-radius: 50%;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
        transition: transform 3s cubic-bezier(0.25, 0.1, 0.25, 1);
    }
    
    .wheel.spinning {
        transition: transform 3s cubic-bezier(0.25, 0.1, 0.25, 1);
    }
    
    .emoji-text {
        font-size: 28px;
        user-select: none;
    }
    
    .name-text {
        font-size: 18px;
        font-weight: bold;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.8);
        user-select: none;
    }
    
    .spin-button {
        background: linear-gradient(45deg, #ff6b6b, #ee5a24);
        color: white;
        border: none;
        padding: 1rem 2rem;
        font-size: 1.2rem;
        font-weight: bold;
        border-radius: 50px;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        margin-bottom: 2rem;
    }
    
    .spin-button:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.3);
    }
    
    .spin-button:disabled {
        opacity: 0.7;
        cursor: not-allowed;
        transform: none;
    }
    
    .spin-button.spinning {
        animation: pulse 1s infinite;
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    .result {
        text-align: center;
        padding: 1.5rem;
        background: rgba(255,255,255,0.95);
        border-radius: 15px;
        border: 3px solid;
        backdrop-filter: blur(10px);
        animation: slideUp 0.5s ease-out;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    @keyframes slideUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .result h2 {
        margin: 0 0 1rem 0;
        font-size: 1.5rem;
    }
    
    .selected-theme {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
        margin-bottom: 1.5rem;
    }
    
    .selected-emoji {
        font-size: 2rem;
    }
    
    .selected-name {
        font-size: 1.5rem;
        font-weight: bold;
    }
    
    .action-buttons {
        display: flex;
        gap: 1rem;
        justify-content: center;
        flex-wrap: wrap;
    }
    
    .confirm-button, .cancel-button {
        padding: 0.75rem 1.5rem;
        border: none;
        border-radius: 25px;
        font-weight: bold;
        cursor: pointer;
        transition: all 0.3s ease;
        font-size: 1rem;
    }
    
    .confirm-button {
        color: white;
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
    }
    
    .confirm-button:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
    }
    
    .cancel-button {
        background: #95a5a6;
        color: white;
    }
    
    .cancel-button:hover:not(:disabled) {
        background: #7f8c8d;
        transform: translateY(-2px);
    }
    
    .confirm-button:disabled, .cancel-button:disabled {
        opacity: 0.7;
        cursor: not-allowed;
        transform: none;
    }
    
    @media (max-width: 600px) {
        .wheel {
            width: 300px;
            height: 300px;
        }
        
        h1 {
            font-size: 2rem;
        }
        
        .emoji-text {
            font-size: 20px;
        }
        
        .name-text {
            font-size: 12px;
        }
        
        .action-buttons {
            flex-direction: column;
            align-items: center;
        }
        
        .confirm-button, .cancel-button {
            width: 100%;
            max-width: 250px;
        }
    }
</style>