<script>
    export let chatLog = [];
</script>

<div class="chat-log">
    {#each chatLog as msg}
        <div class={msg.role}>
            {#if msg.role === "user"}
                You: {msg.content}
            {:else}
                {msg.content}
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
        padding: 1rem;          /* More padding for readability */
        box-sizing: border-box;
        font-family: inherit;
        background: #f5f5f5;    /* Optional: subtle background */
        border-radius: 16px;      /* Optional: rounded corners */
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
    }
</style>