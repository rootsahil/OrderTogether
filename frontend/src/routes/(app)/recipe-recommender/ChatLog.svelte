<!-- ChatLog.svelte -->
<script>
    export let chatLog = [];
    
    // Simple markdown parser for recipe formatting
    function parseMarkdown(text) {
        if (!text) return '';
        
        return text
            // Headers
            .replace(/^### (.+)$/gm, '<h3 style="color: #1976d2; font-size: 1.1rem; margin: 1rem 0 0.5rem 0;">$1</h3>')
            .replace(/^## (.+)$/gm, '<h2 style="color: #2c5530; font-size: 1.3rem; margin: 1.2rem 0 0.6rem 0;">$1</h2>')
            
            // Bold text
            .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
            
            // Numbered lists
            .replace(/^(\d+\.\s)(.+)$/gm, '<div style="margin: 0.5rem 0; padding: 0.3rem; background: #fff8e1; border-radius: 4px;"><strong style="color: #ff9800;">$1</strong>$2</div>')
            
            // Bullet points
            .replace(/^[*\-•]\s(.+)$/gm, '<div style="margin: 0.2rem 0; padding: 0.2rem; background: #e8f5e8; border-radius: 3px;">• $1</div>')
            
            // Line breaks
            .replace(/\n\n/g, '<br><br>')
            .replace(/\n/g, '<br>');
    }
</script>

<div class="chat-log">
    {#each chatLog as msg}
        <div class={msg.role}>
            {#if msg.role === "user"}
                You: {msg.content}
            {:else}
                {@html parseMarkdown(msg.content)}
            {/if}
        </div>
    {/each}
</div>

<style>
    .chat-log {
        height: 100%;
        width: 100%;
        overflow-y: auto;
        margin-bottom: 1rem;
        padding: 1rem;
        box-sizing: border-box;
        font-family: inherit;
        background: #f5f5f5;
        border-radius: 16px;
    }
    
    .user {
        text-align: right;
        color: #1976d2;
        margin: 0.5rem 0;
    }
    
    .assistant {
        text-align: left;
        color: #388e3c;
        margin: 0.5rem 0;
        line-height: 1.5;
    }
</style>