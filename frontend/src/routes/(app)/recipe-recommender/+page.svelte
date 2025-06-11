<script>
    import ChatLog from './ChatLog.svelte';
    export let title = "Recipe Recommender";

    let userInput = "";
    let chatLog = [];
    let loading = false;

    async function recommendRecipe(messages) {
        const res = await fetch('/recipe-recommender/api', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ messages })
        });
        return await res.json();
    }

    async function sendMessage() {
        if (!userInput.trim()) return;
        loading = true;
        const prompt = "Generate a recipe using the following ingredients: " + userInput;
        chatLog = [...chatLog, { role: "user", content: prompt }];
        try {
            const res = await recommendRecipe(chatLog);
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
</script>

<svelte:head>
    <title>{title}</title>
</svelte:head>

<main>
    <h1>{title}</h1>
    <div class="chatbox">
        <ChatLog {chatLog} />
        <form on:submit|preventDefault={sendMessage}>
            <input
                type="text"
                bind:value={userInput}
                placeholder="Enter ingredients to get a recipe recommendation..."
                disabled={loading}
                autocomplete="off"
            />
            <button type="submit" disabled={loading || !userInput.trim()}>Send</button>
        </form>
        {#if loading}
            <div class="loading">Thinking...</div>
        {/if}
    </div>
    <footer class="footer">
        Powered by Groq
    </footer>
</main>

<style>
    main {
        padding: 2rem;
        text-align: center;
        font-family: 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
    }
    .chatbox {
        max-height: 70%;
        min-height: 50%; /* Ensures the chatbox has a minimum height */
        max-width: 80%;
        margin: 2rem auto;
        background: #fafafa;
        border-radius: 16px;
        padding: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        font-family: 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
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
        font-size: 0.95rem;
        text-align: center;
        letter-spacing: 0.5px;
    }
</style>