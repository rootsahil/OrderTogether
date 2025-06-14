<script lang="ts">
  import { createEventDispatcher, onMount } from "svelte";
  import confetti from "canvas-confetti";

  export let title = "All set!";
  export let message = "";
  export let redirectAfter = 2500; // ms
  const dispatch = createEventDispatcher();
  export let showButton = true;

  onMount(() => {
    // one quick blast of confetti 🎊
    confetti({ particleCount: 160, spread: 70, origin: { y: 0.6 } });

    // auto-close + let parent decide what to do next
    const timer = setTimeout(() => dispatch("close"), redirectAfter);
    return () => clearTimeout(timer);
  });
</script>

<div class="backdrop">
  <div class="modal">
    <span class="emoji">🎉</span>
    <h2>{title}</h2>
    <p>{message}</p>
    {#if showButton}
      <button class="btn" on:click={() => dispatch("close")}>
        Go to dashboard →
      </button>
    {/if}
  </div>
</div>

<style>
  .backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.55);
    display: grid;
    place-items: center;
    z-index: 2000;
  }
  .modal {
    width: min(90%, 420px);
    background: white;
    border-radius: 20px;
    padding: 2.5rem 2rem;
    text-align: center;
    box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
    animation: pop 0.35s cubic-bezier(0.2, 1.4, 0.6, 1);
  }
  .emoji {
    font-size: 3rem;
    display: block;
  }
  h2 {
    margin: 0.75rem 0 0.25rem;
    font-size: 1.9rem;
    font-weight: 800;
  }
  p {
    color: #4a5568;
    margin-bottom: 1.25rem;
  }
  .btn {
    background: linear-gradient(45deg, #10b981, #3b82f6);
    color: #fff;
    font-weight: 600;
    padding: 0.8rem 1.75rem;
    border-radius: 12px;
    border: none;
    cursor: pointer;
  }
  @keyframes pop {
    0% {
      transform: scale(0.7);
    }
    100% {
      transform: scale(1);
    }
  }
</style>
