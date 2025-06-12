<script>
    import { page } from '$app/stores';
    import { auth, logoutUser, DJANGO_API_URL } from '$lib/authStore.js';

    // Helper to check if a link is active
    function isActive(path) {
        return $page.url.pathname.startsWith(path);
    }
</script>

<aside class="sidebar-container">
    <div class="sidebar-header">
        <a href="/dashboard" class="logo">🛒 OrderTogether</a>
    </div>

    {#if $auth.isAuthenticated}
        <nav class="main-nav">
            <a href="/dashboard" class:active={isActive('/dashboard')}>
                <span>🏠</span> Dashboard
            </a>
            <a href="/orders" class:active={isActive('/orders')}>
                <span>🛍️</span> My Orders
            </a>
            <a href="/catalogue" class:active={isActive('/catalogue')}>
                <span>🛒</span> Products
            </a>
            <a href="/recipe-recommender" class:active={isActive('/recipe-recommender')}>
                <span>🍳</span> Recipes
            </a>
            <a href="/profile" class:active={isActive('/profile')}>
                <span>👤</span> My Profile
            </a>
        </nav>
    {/if}

    <div class="sidebar-footer">
        {#if $auth.isAuthenticated && $auth.user}
            <div class="user-profile-widget">
                <div class="avatar">
                    {#if $auth.user.profile_picture_url}
                        <img src="{DJANGO_API_URL}{$auth.user.profile_picture_url}" alt={$auth.user.username} />
                    {:else}
                        <span>{$auth.user.username.charAt(0).toUpperCase()}</span>
                    {/if}
                </div>
                <div class="user-info">
                    <span class="username">{$auth.user.username}</span>
                    <span class="role">{$auth.user.role}</span>
                </div>
                <button class="logout-button" on:click={logoutUser} title="Logout">
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" width="20" height="20">
                        <path fill-rule="evenodd" d="M7.5 3.75A1.5 1.5 0 006 5.25v13.5a1.5 1.5 0 001.5 1.5h6a1.5 1.5 0 001.5-1.5V15a.75.75 0 011.5 0v3.75a3 3 0 01-3 3h-6a3 3 0 01-3-3V5.25a3 3 0 013-3h6a3 3 0 013 3V9A.75.75 0 0115 9V5.25a1.5 1.5 0 00-1.5-1.5h-6zm10.72 4.72a.75.75 0 011.06 0l3 3a.75.75 0 010 1.06l-3 3a.75.75 0 11-1.06-1.06l1.72-1.72H9a.75.75 0 010-1.5h10.94l-1.72-1.72a.75.75 0 010-1.06z" clip-rule="evenodd" />
                    </svg>
                </button>
            </div>
        {:else}
             <div class="login-prompt">
                 <a href="/login" class="btn-login">Login / Register</a>
             </div>
        {/if}
    </div>
</aside>

<style>
    /* All the styles for the sidebar go here */
    .sidebar-container {
        background-color: #111827; /* A dark, modern background */
        color: #d1d5db;
        display: flex;
        flex-direction: column;
        padding: 1.5rem;
        border-right: 1px solid #1f2937;
        grid-row: 1 / -1; /* Make sidebar span all rows */
    }
    .sidebar-header {
        margin-bottom: 2rem;
    }
    .logo {
        font-size: 1.5rem;
        font-weight: 800;
        color: white;
        text-decoration: none;
    }
    .main-nav {
        display: flex;
        flex-direction: column;
        gap: 0.5rem;
        flex-grow: 1;
    }
    .main-nav a {
        display: flex;
        align-items: center;
        gap: 1rem;
        padding: 0.75rem 1rem;
        border-radius: 8px;
        text-decoration: none;
        color: #d1d5db;
        font-weight: 500;
        font-size: 1.05rem;
        transition: all 0.2s ease;
    }
    .main-nav a:hover {
        background-color: #374151;
        color: white;
    }
    .main-nav a.active {
        background: linear-gradient(90deg, #10B981, #3b82f6);
        color: white;
        box-shadow: 0 4px 10px rgba(0,0,0,0.2);
    }
    .sidebar-footer {
        margin-top: auto;
    }
    .user-profile-widget {
        display: grid;
        grid-template-columns: auto 1fr auto;
        align-items: center;
        gap: 0.75rem;
        background-color: #1f2937;
        padding: 0.75rem;
        border-radius: 10px;
    }
    .avatar {
        width: 40px; height: 40px; border-radius: 50%;
        background-color: #4f46e5; display: flex; align-items: center;
        justify-content: center; font-weight: bold; color: white;
        overflow: hidden;
    }
    .avatar img { width: 100%; height: 100%; object-fit: cover; }
    .user-info { display: flex; flex-direction: column; overflow: hidden; }
    .username { font-weight: 600; color: white; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}
    .role { font-size: 0.8rem; color: #9ca3af; text-transform: capitalize; }
    .logout-button {
        background: none; border: none; cursor: pointer; color: #9ca3af;
        padding: 0.5rem; border-radius: 6px; transition: all 0.2s;
    }
    .logout-button:hover { background-color: #4b5563; color: white; }

    .login-prompt {
        padding-top: 1rem;
        border-top: 1px solid #1f2937;
    }
    .btn-login {
        display: block;
        width: 100%;
        text-align: center;
        padding: 0.75rem;
        background-color: #374151;
        color: white;
        text-decoration: none;
        border-radius: 8px;
        font-weight: 600;
        transition: background-color 0.2s;
    }
    .btn-login:hover {
        background-color: #4b5563;
    }
</style>