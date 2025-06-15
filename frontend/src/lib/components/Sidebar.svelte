<script>
    import { page } from "$app/stores";
    import { auth, logoutUser, DJANGO_API_URL } from "$lib/authStore.js";

    export let collapsed = false;

    function toggleSidebar() {
        collapsed = !collapsed;
    }

    // Helper to check if a link is active
    function isActive(path) {
        return $page.url.pathname.startsWith(path);
    }
</script>

<aside class="sidebar-container {collapsed ? 'collapsed' : ''}">
    <div class="sidebar-header">
        <button
            class="sidebar-toggle"
            on:click={toggleSidebar}
            aria-label="Toggle sidebar"
        >
            <svg
                xmlns="http://www.w3.org/2000/svg"
                width="24"
                height="24"
                viewBox="0 0 24 24"
                class:collapsed
            >
                <path
                    fill="currentColor"
                    d="m9.55 12l7.35 7.35q.375.375.363.875t-.388.875t-.875.375t-.875-.375l-7.7-7.675q-.3-.3-.45-.675t-.15-.75t.15-.75t.45-.675l7.7-7.7q.375-.375.888-.363t.887.388t.375.875t-.375.875z"
                />
            </svg>
        </button>
        <a href="/dashboard" class="logo" class:hide={collapsed}>
            <img src="/appLogo2.png" alt="App Logo" style="width: 100px;" />
        </a>
    </div>

    {#if $auth.isAuthenticated}
        <nav class="main-nav">
            <a href="/dashboard" class:active={isActive("/dashboard")}>
                <span class="icon">
                    <!-- material-symbols:home -->
                    <svg
                        xmlns="http://www.w3.org/2000/svg"
                        width="24"
                        height="24"
                        viewBox="0 0 24 24"
                    >
                        <path fill="#fff" d="M4 21V9l8-6l8 6v12h-6v-7h-4v7z" />
                    </svg>
                </span>
                <span class:hide={collapsed}>Dashboard</span>
            </a>
            <a href="/order-summary" class:active={isActive("/order-summary")}>
                <span class="icon">
                    <!-- material-symbols:receipt-long-rounded -->
                    <svg
                        xmlns="http://www.w3.org/2000/svg"
                        width="24"
                        height="24"
                        viewBox="0 0 24 24"
                    >
                        <path
                            fill="#fff"
                            d="M6 22q-1.25 0-2.125-.875T3 19v-2q0-.425.288-.712T4 16h2V2.6q0-.175.15-.238t.275.063l.725.725q.15.15.35.15t.35-.15l.8-.8Q8.8 2.2 9 2.2t.35.15l.8.8q.15.15.35.15t.35-.15l.8-.8q.15-.15.35-.15t.35.15l.8.8q.15.15.35.15t.35-.15l.8-.8q.15-.15.35-.15t.35.15l.8.8q.15.15.35.15t.35-.15l.8-.8q.15-.15.35-.15t.35.15l.8.8q.15.15.35.15t.35-.15l.725-.725q.125-.125.275-.063T21 2.6V19q0 1.25-.875 2.125T18 22zm12-2q.425 0 .713-.288T19 19V5H8v11h8q.425 0 .713.288T17 17v2q0 .425.288.713T18 20M10 7h4q.425 0 .713.288T15 8t-.288.713T14 9h-4q-.425 0-.712-.288T9 8t.288-.712T10 7m0 3h4q.425 0 .713.288T15 11t-.288.713T14 12h-4q-.425 0-.712-.288T9 11t.288-.712T10 10m7-1q-.425 0-.712-.288T16 8t.288-.712T17 7t.713.288T18 8t-.288.713T17 9m0 3q-.425 0-.712-.288T16 11t.288-.712T17 10t.713.288T18 11t-.288.713T17 12"
                        />
                    </svg>
                </span>
                <span class:hide={collapsed}>Order Summary</span>
            </a>
            <a href="/theme" class:active={isActive("/theme")}>
                <span class="icon">
                    <!-- Chopsticks -->
                    <svg
                        xmlns="http://www.w3.org/2000/svg"
                        width="24"
                        height="24"
                        viewBox="0 0 24 24"
                        stroke="#fff"
                        stroke-width="1.25"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                    >
                        <path
                            fill="#fff"
                            d="M4 11h16a1 1 0 0 1 1 1v.5c0 1.5 -2.517 5.573 -4 6.5v1a1 1 0 0 1 -1 1h-8a1 1 0 0 1 -1 -1v-1c-1.687 -1.054 -4 -5 -4 -6.5v-.5a1 1 0 0 1 1 -1z"
                        />
                        <path d="M19 7l-14 1" />
                        <path d="M19 2l-14 3" />
                    </svg>
                </span>
                <span class:hide={collapsed}>Theme</span>
            </a>
            <a
                href="/recipe-recommender"
                class:active={isActive("/recipe-recommender")}
            >
                <!-- material-symbols:skillet-cooktop-rounded -->
                <span class="icon">
                    <svg
                        xmlns="http://www.w3.org/2000/svg"
                        width="24"
                        height="24"
                        viewBox="0 0 24 24"
                    >
                        <path
                            fill="#fff"
                            d="M6 15q-1.25 0-2.125-.875T3 12V9q0-.425.288-.712T4 8h12.025q.125-.825.675-1.475t1.35-.925l3.675-1.225q.4-.125.775.05T23 5t-.062.775t-.588.5L18.675 7.5q-.3.1-.488.363T18 8.45V12q0 1.25-.875 2.125T15 15zm3 5v-2H3q-.425 0-.712-.288T2 17t.288-.712T3 16h6q.825 0 1.413.588T11 18v2q0 .425-.288.713T10 21t-.712-.288T9 20m4 0v-2q0-.825.588-1.412T15 16h6q.425 0 .713.288T22 17t-.288.713T21 18h-6v2q0 .425-.288.713T14 21t-.712-.288T13 20"
                        />
                    </svg>
                </span>
                <span class:hide={collapsed}>Recipes</span>
            </a>
            <a href="/profile" class:active={isActive("/profile")}>
                <span class="icon">
                    <!-- material-symbols:person -->
                    <svg
                        xmlns="http://www.w3.org/2000/svg"
                        width="24"
                        height="24"
                        viewBox="0 0 24 24"
                    >
                        <path
                            fill="#fff"
                            d="M12 12q-1.65 0-2.825-1.175T8 8t1.175-2.825T12 4t2.825 1.175T16 8t-1.175 2.825T12 12m-8 8v-2.8q0-.85.438-1.562T5.6 14.55q1.55-.775 3.15-1.162T12 13t3.25.388t3.15 1.162q.725.375 1.163 1.088T20 17.2V20z"
                        />
                    </svg>
                </span>
                <span class:hide={collapsed}>My Profile</span>
            </a>
        </nav>
    {/if}

    <div class="sidebar-footer">
        {#if $auth.isAuthenticated && $auth.user}
            <div class="user-profile-widget" class:collapsed>
                <div class="avatar">
                    {#if $auth.user.profile_picture_url}
                        <img
                            src="{DJANGO_API_URL}{$auth.user
                                .profile_picture_url}"
                            alt={$auth.user.username}
                        />
                    {:else}
                        <span
                            >{$auth.user.username.charAt(0).toUpperCase()}</span
                        >
                    {/if}
                </div>
                <div class="user-info" class:hide={collapsed}>
                    <span class="username">{$auth.user.username}</span>
                    <span class="role">{$auth.user.role}</span>
                </div>
                <button
                    aria-label="Logout"
                    class="logout-button"
                    on:click={logoutUser}
                    title="Logout"
                >
                    <svg
                        xmlns="http://www.w3.org/2000/svg"
                        viewBox="0 0 24 24"
                        fill="currentColor"
                        width="20"
                        height="20"
                    >
                        <path
                            fill-rule="evenodd"
                            d="M7.5 3.75A1.5 1.5 0 006 5.25v13.5a1.5 1.5 0 001.5 1.5h6a1.5 1.5 0 001.5-1.5V15a.75.75 0 011.5 0v3.75a3 3 0 01-3 3h-6a3 3 0 01-3-3V5.25a3 3 0 013-3h6a3 3 0 013 3V9A.75.75 0 0115 9V5.25a1.5 1.5 0 00-1.5-1.5h-6zm10.72 4.72a.75.75 0 011.06 0l3 3a.75.75 0 010 1.06l-3 3a.75.75 0 11-1.06-1.06l1.72-1.72H9a.75.75 0 010-1.5h10.94l-1.72-1.72a.75.75 0 010-1.06z"
                            clip-rule="evenodd"
                        />
                    </svg>
                </button>
            </div>
        {:else}
            <div class="login-prompt">
                <a href="/login" class="btn-login" class:hide={collapsed}
                    >Login / Register</a
                >
            </div>
        {/if}
    </div>
</aside>

<style>
    .sidebar-container {
        background: linear-gradient(
            to right,
            #6366f1,
            #8b5cf6
        ); /* indigo-500 to purple-600 */
        color: white;
        padding: 1rem;
        border-radius: 0.75rem;
        display: flex;
        flex-direction: column;
        grid-row: 1 / -1;
    }
    .sidebar-container:not(.collapsed) {
        width: max-content; /* allow content to define width */
        min-width: 260px; /* minimum width for aesthetics */
        max-width: 340px; /* optional: prevent excessive width */
    }
    .sidebar-container.collapsed {
        width: 72px;
        min-width: 72px;
        max-width: 72px;
        padding-left: 0.5rem;
        padding-right: 0.5rem;
    }
    .sidebar-header {
        margin-bottom: 2rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .sidebar-toggle {
        background: none;
        border: none;
        color: #d1d5db;
        cursor: pointer;
        padding: 0.25rem;
        border-radius: 6px;
        margin-right: 0.5rem;
        transition: background 0.2s;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .sidebar-toggle:hover {
        background: #374151;
    }
    .sidebar-toggle svg {
        transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .sidebar-toggle svg.collapsed {
        transform: rotate(180deg);
    }
    .logo {
        font-size: 1.5rem;
        font-weight: 800;
        color: white;
        text-decoration: none;
        transition: opacity 0.2s;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        white-space: nowrap;
        min-width: 0;
    }
    /* .logo-emoji {
        font-size: 1.5rem;
        line-height: 1;
    }
    .logo-text {
        line-height: 1;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        max-width: 200px;
        display: inline-block;
    } */
    .hide {
        opacity: 0;
        width: 0;
        pointer-events: none;
        overflow: hidden;
        display: inline-block;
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
        color: white;
        font-weight: 500;
        font-size: 1.05rem;
        transition: all 0.2s ease;
    }
    .main-nav a .icon {
        min-width: 24px;
        text-align: center;
        font-size: 1.2rem;
    }
    .main-nav a:hover {
        background-color: #374151;
        color: white;
    }
    .main-nav a.active {
        background: linear-gradient(90deg, #10b981, #3b82f6);
        color: white;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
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
    .user-profile-widget.collapsed {
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    .user-profile-widget.collapsed .logout-button {
        margin-top: 0.75rem;
    }
    .avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background-color: #4f46e5;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        color: white;
        overflow: hidden;
    }
    .avatar img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    .user-info {
        display: flex;
        flex-direction: column;
        overflow: hidden;
    }
    .user-info.hide {
        display: none;
    }
    .username {
        font-weight: 600;
        color: white;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .role {
        font-size: 0.8rem;
        color: #9ca3af;
        text-transform: capitalize;
    }
    .logout-button {
        background: none;
        border: none;
        cursor: pointer;
        color: #9ca3af;
        padding: 0.5rem;
        border-radius: 6px;
        transition: all 0.2s;
    }
    .logout-button:hover {
        background-color: #4b5563;
        color: white;
    }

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
