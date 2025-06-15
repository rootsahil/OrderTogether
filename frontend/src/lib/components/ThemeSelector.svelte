<script>
    import ThemeSelector from '$lib/components/ThemeSelector.svelte';
    import { auth } from '$lib/authStore';
    import { onMount } from 'svelte';
    export let data;
    
    // Aggressive debug logging - multiple methods
    console.error('🚨 FORCED ERROR LOG - PAGE LOADING');
    console.warn('⚠️ FORCED WARN LOG - PAGE LOADING');
    console.info('ℹ️ FORCED INFO LOG - PAGE LOADING');
    console.log('📝 FORCED LOG - PAGE LOADING');
    alert('🔍 DEBUG ALERT - Check if you see this popup!');
    
    // Debug logging
    console.log('=== PAGE DEBUG INFO ===');
    console.log('Full data object:', data);
    console.log('data.kitchen:', data.kitchen);
    console.log('data.kitchen type:', typeof data.kitchen);
    console.log('Auth token present:', $auth.token ? 'Yes' : 'No');
    console.log('User:', data.user || 'Not available');
    console.log('========================');
    
    onMount(() => {
        console.error('🚨 ONMOUNT - Component mounted');
        console.log('🏠 ONMOUNT - Kitchen check:', data.kitchen ? 'Has kitchen' : 'No kitchen');
        
        // Force a visible alert
        setTimeout(() => {
            alert(`Kitchen Status: ${data.kitchen ? 'HAS KITCHEN' : 'NO KITCHEN'}`);
        }, 1000);
    });
    </script>
    
    <div class="debug-container">
        <h1>Kitchen Theme Selector Page</h1>
        
        <!-- Debug Information Panel -->
        <details class="debug-panel">
            <summary>🔍 Debug Information</summary>
            <div class="debug-content">
                <h3>Data Object:</h3>
                <pre>{JSON.stringify(data, null, 2)}</pre>
                
                <h3>Kitchen Status:</h3>
                <p><strong>data.kitchen:</strong> {data.kitchen ? 'Present' : 'Null/Undefined'}</p>
                {#if data.kitchen}
                    <p><strong>Kitchen ID:</strong> {data.kitchen.id}</p>
                    <p><strong>Kitchen Name:</strong> {data.kitchen.name || 'N/A'}</p>
                {/if}
                
                <h3>Auth Status:</h3>
                <p><strong>Token:</strong> {$auth.token ? 'Present' : 'Missing'}</p>
                <p><strong>User:</strong> {data.user?.username || 'Not available'}</p>
            </div>
        </details>
    
        <!-- Main Content -->
        {#if data.kitchen}
            <div class="success-message">
                <h2>✅ Kitchen Found</h2>
                <p>Kitchen: <strong>{data.kitchen.name || data.kitchen.id}</strong></p>
                <p>Loading theme selector...</p>
            </div>
            <ThemeSelector kitchenId={data.kitchen.id} authToken={$auth.token} />
        {:else}
            <div class="no-kitchen-message">
                <h2>🚫 No Kitchen Available</h2>
                <p>You are not currently in a kitchen. Please join or create one.</p>
                
                <!-- Potential Actions -->
                <div class="action-suggestions">
                    <h3>What you can do:</h3>
                    <ul>
                        <li>Create a new kitchen</li>
                        <li>Join an existing kitchen</li>
                        <li>Check if you need to log in</li>
                    </ul>
                </div>
    
                <!-- Troubleshooting -->
                <details class="troubleshooting">
                    <summary>🛠️ Troubleshooting</summary>
                    <div class="troubleshooting-content">
                        <h4>Common Issues:</h4>
                        <ol>
                            <li><strong>Not logged in:</strong> Make sure you're authenticated</li>
                            <li><strong>No kitchen membership:</strong> You may need to create or join a kitchen first</li>
                            <li><strong>Session expired:</strong> Try refreshing the page or logging in again</li>
                            <li><strong>Backend issue:</strong> The kitchen data might not be loading from the server</li>
                        </ol>
                        
                        <h4>Check your page load function:</h4>
                        <p>Make sure your <code>+page.server.js</code> or <code>+layout.server.js</code> is properly loading kitchen data.</p>
                    </div>
                </details>
            </div>
        {/if}
    </div>
    
    <style>
        .debug-container {
            padding: 2rem;
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
        }
    
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 2rem;
        }
    
        .debug-panel {
            background: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 2rem;
        }
    
        .debug-panel summary {
            cursor: pointer;
            font-weight: bold;
            color: #495057;
            padding: 0.5rem;
        }
    
        .debug-content {
            margin-top: 1rem;
            padding-top: 1rem;
            border-top: 1px solid #dee2e6;
        }
    
        .debug-content h3 {
            color: #495057;
            margin: 1rem 0 0.5rem 0;
        }
    
        .debug-content pre {
            background: #f1f3f4;
            padding: 1rem;
            border-radius: 4px;
            overflow-x: auto;
            font-size: 0.9rem;
            border: 1px solid #e0e0e0;
        }
    
        .success-message {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 2rem;
            text-align: center;
        }
    
        .success-message h2 {
            margin: 0 0 1rem 0;
        }
    
        .no-kitchen-message {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
            padding: 2rem;
            border-radius: 8px;
            text-align: center;
        }
    
        .no-kitchen-message h2 {
            margin: 0 0 1rem 0;
            color: #d63031;
        }
    
        .action-suggestions {
            margin: 2rem 0;
            text-align: left;
        }
    
        .action-suggestions h3 {
            color: #333;
            margin-bottom: 1rem;
        }
    
        .action-suggestions ul {
            list-style-type: none;
            padding: 0;
        }
    
        .action-suggestions li {
            background: #e3f2fd;
            margin: 0.5rem 0;
            padding: 0.75rem;
            border-radius: 4px;
            border-left: 4px solid #2196f3;
        }
    
        .troubleshooting {
            margin-top: 2rem;
            background: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            padding: 1rem;
        }
    
        .troubleshooting summary {
            cursor: pointer;
            font-weight: bold;
            color: #495057;
            padding: 0.5rem;
        }
    
        .troubleshooting-content {
            margin-top: 1rem;
            padding-top: 1rem;
            border-top: 1px solid #dee2e6;
            text-align: left;
        }
    
        .troubleshooting-content h4 {
            color: #495057;
            margin: 1rem 0 0.5rem 0;
        }
    
        .troubleshooting-content ol {
            padding-left: 1.5rem;
        }
    
        .troubleshooting-content li {
            margin: 0.5rem 0;
            line-height: 1.5;
        }
    
        .troubleshooting-content code {
            background: #f1f3f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: monospace;
            color: #d63031;
        }
    </style>