<script>
    import { auth } from "$lib/authStore";
    import { page } from "$app/stores";
    import { baseURL } from "$lib/constants";
    import { onMount } from "svelte";
    import { goto } from "$app/navigation";
    import { getCookie } from "$lib/utils";
    import SuccessModal from "$lib/components/SuccessModal.svelte";

    /** @type {import('./$types').PageData} */
    export let data;

    // We get the user's name from the parent layout data for a personal touch
    $: username = data.user?.username || "there";

    let isNavigating = {}; // Use an object to track loading state per kitchen
    let showSuccess = false;

    async function goToSharedCart(kitchenId) {
        isNavigating[kitchenId] = true; // Set loading state for this specific kitchen
        try {
            const res = await fetch(
                `${baseURL}/api/kitchens/${kitchenId}/active-cart/`,
                {
                    credentials: "include",
                },
            );

            if (!res.ok) {
                const errData = await res.json();
                throw new Error(
                    errData.error || "Could not open the kitchen's cart.",
                );
            }

            const { shared_cart_id } = await res.json();

            // Navigate to the main shopping page with the correct cart ID!
            goto(`/shop/${shared_cart_id}`);
        } catch (err) {
            alert(err.message); // Simple error feedback
            isNavigating[kitchenId] = false; // Reset loading state on error
        }
    }

    function formatDate(dateString) {
        if (!dateString) return "";
        const options = { weekday: "long", hour: "numeric", minute: "2-digit" };
        return new Date(dateString).toLocaleDateString("en-US", options);
    }

    let showInviteModal = false;
    let showLeaveModal = false;

    // Admin Invite Logic
    let copyButtonText = "Copy Link";
    let isGeneratingLink = false;
    let inviteLink = "";
    let joinError = "";

    async function generateInviteLink() {
        if (!data.kitchen?.id) return;
        isGeneratingLink = true;
        copyButtonText = "Copy Link";
        try {
            const csrfToken = getCookie("csrftoken");
            const res = await fetch(
                `${baseURL}/api/kitchens/${data.kitchen.id}/invites/`,
                {
                    method: "POST",
                    headers: { "X-CSRFToken": csrfToken },
                    credentials: "include",
                },
            );
            const result = await res.json();
            if (!res.ok)
                throw new Error(result.error || "Failed to create link");
            inviteLink = result.invite_link;
        } catch (e) {
            inviteLink = `Error: ${e.message}`;
        }
        isGeneratingLink = false;
    }

    async function joinKitchen() {
        joinError = "";
        if (!inviteLink.trim()) {
            joinError = "Please enter a valid invite link.";
            return;
        }
        const match = inviteLink.match(/join\/([0-9a-fA-F-]{36})/);
        if (!match) {
            joinError = "Invalid invite link format.";
            return;
        }
        const inviteToken = match[1];
        const csrfToken = getCookie("csrftoken");

        try {
            const res = await fetch(
                `${baseURL}/api/kitchens/invites/${inviteToken}/accept/`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": csrfToken,
                    },
                    credentials: "include",
                },
            );
            const responseData = await res.json();
            if (!res.ok) {
                joinError =
                    responseData.error ||
                    responseData.message ||
                    "Failed to join kitchen.";
                return;
            }
            showSuccess = true;
        } catch (e) {
            joinError = "Something went wrong. Please try again.";
        }
    }

    // Member Leave Logic
    let isLeaving = false;
    let leaveError = "";

    async function leaveKitchen() {
        isLeaving = true;
        leaveError = "";
        const kitchenId = data.kitchen.id;
        const csrfToken = getCookie("csrftoken");
        try {
            const response = await fetch(
                `${baseURL}/api/kitchens/${kitchenId}/leave/`,
                {
                    method: "POST",
                    headers: { "X-CSRFToken": csrfToken },
                    credentials: "include",
                },
            );
            const responseData = await response.json();
            if (!response.ok)
                throw new Error(
                    responseData.error || "Failed to leave kitchen.",
                );
            showLeaveModal = false;
            alert(responseData.message);
            goto("/dashboard", { invalidateAll: true });
        } catch (err) {
            leaveError = err.message;
        }
        isLeaving = false;
    }

    // General Functions
    function handleOpenInviteModal() {
        showInviteModal = true;
        generateInviteLink();
    }

    function copyLinkToClipboard() {
        navigator.clipboard.writeText(inviteLink).then(() => {
            copyButtonText = "Copied!";
        });
    }

    function handleKeydown(event) {
        if (event.key === "Escape") {
            showInviteModal = false;
            showLeaveModal = false;
        }
    }

    onMount(() => {
        // Check server-side auth data first, then client-side store
        if (data.isAuthenticated) {
            // Update client store with server data
            auth.set({
                isAuthenticated: data.isAuthenticated,
                user: data.user,
                csrfToken: data.csrfToken,
                isLoading: false,
            });
            window.addEventListener("keydown", handleKeydown);
            return () => window.removeEventListener("keydown", handleKeydown);
        } else if (!$auth.isAuthenticated) {
            // Only redirect if both server and client say not authenticated
            goto("/login");
        }
    });
</script>

<svelte:head>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
        href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap"
        rel="stylesheet"
    />
    <title>Dashboard | Together</title>
</svelte:head>

{#if showSuccess}
    <SuccessModal
        title="🎉 You've joined!"
        message="Head over to your dashboard and add your first items."
        redirectAfter={1800}
        showButton={false}
        on:close={() => {
            showSuccess = false; // (1) unmount the modal
            goto("/dashboard", { invalidateAll: true }); // (2) fresh data load
        }}
    />
{/if}

{#if data.status === "member" && data.kitchen}
    <!-- MEMBER VIEW: No dashboard-container wrapper -->
    <div class="member-view-active">
        <div class="page-header">
            <h1>{data.kitchen.name}</h1>
            <p class="subtitle">Welcome to your kitchen hub!</p>
        </div>
        <div class="content-area">
            <div class="card">
                <h2>🧑‍🤝‍🧑 Members</h2>
                <div class="member-list">
                    {#each data.kitchen.members as member (member.id)}
                        <div class="member-item" title={member.username}>
                            <div class="avatar">
                                {#if member.profile_picture_url}
                                    <img
                                        src="{baseURL}{member.profile_picture_url}"
                                        alt={member.username}
                                    />
                                {:else}
                                    <span
                                        >{member.username
                                            .charAt(0)
                                            .toUpperCase()}</span
                                    >
                                {/if}
                            </div>
                            <div class="member-info">
                                <span class="member-name"
                                    >{member.username}</span
                                >
                                {#if member.id === data.kitchen.admin.id}
                                    <span class="admin-badge">Admin</span>
                                {/if}
                            </div>
                        </div>
                    {/each}
                </div>
                {#if $auth.user?.id === data.kitchen.admin.id}
                    <button
                        class="btn btn-secondary"
                        on:click={handleOpenInviteModal}
                        >+ Invite New Members
                    </button>
                {/if}
            </div>

            <div class="card">
                <h2>🛍️ Shared Basket</h2>
                {#if data.kitchen.delivery_day !== null || data.kitchen.active_order}
                    <p class="status-active">
                        The kitchen's shared basket is open! Click below to add
                        your items and join the group order.
                    </p>
                    <button
                        class="btn btn-primary-gradient"
                        on:click={() => goToSharedCart(data.kitchen.id)}
                        disabled={isNavigating[data.kitchen.id]}
                    >
                        {isNavigating[data.kitchen.id]
                            ? "Opening..."
                            : "Add Items to Shared Basket"}
                    </button>
                {:else}
                    <p class="status-inactive">
                        This kitchen doesn't have a weekly delivery schedule
                        yet. The admin needs to set one up to start an order.
                    </p>
                    {#if $auth.user?.id === data.kitchen.admin.id}
                        <a
                            href="/kitchens/{data.kitchen.id}/schedule"
                            class="btn btn-secondary"
                            style="width: 100%; margin-top: 1rem;"
                            >Set Up Weekly Delivery</a
                        >
                    {/if}
                {/if}
            </div>
        </div>

        <div class="actions-footer">
            {#if $auth.user?.id !== data.kitchen.admin.id}
                <button
                    class="btn btn-danger"
                    on:click={() => (showLeaveModal = true)}
                >
                    Leave this Kitchen
                </button>
            {/if}
        </div>
        {#if showInviteModal}
            <div
                class="modal-backdrop"
                on:click={() => (showInviteModal = false)}
            >
                <div class="modal-content" on:click|stopPropagation>
                    <h2>Invite Members to {data.kitchen.name}</h2>
                    <p>
                        Share this link with your flatmates. It will expire in
                        48 hours.
                    </p>
                    {#if isGeneratingLink}
                        <div class="link-box loading">Generating link...</div>
                    {:else}
                        <div class="link-box">
                            <input type="text" readonly value={inviteLink} />
                            <button
                                on:click={copyLinkToClipboard}
                                disabled={!inviteLink ||
                                    inviteLink.includes("error")}
                            >
                                {copyButtonText}
                            </button>
                        </div>
                    {/if}
                    <button
                        class="btn-close"
                        on:click={() => (showInviteModal = false)}>Close</button
                    >
                </div>
            </div>
        {/if}
        {#if showLeaveModal}
            <div
                class="modal-backdrop"
                on:click={() => (showLeaveModal = false)}
            >
                <div class="modal-content" on:click|stopPropagation>
                    <h2>Leave {data.kitchen.name}?</h2>
                    <p>
                        Are you sure? If you leave, you will need a new
                        invitation to rejoin.
                    </p>
                    {#if leaveError}<p class="error-message">
                            {leaveError}
                        </p>{/if}
                    <div class="modal-buttons">
                        <button
                            class="btn btn-secondary"
                            on:click={() => (showLeaveModal = false)}
                            disabled={isLeaving}>Cancel</button
                        >
                        <button
                            class="btn btn-danger"
                            on:click={leaveKitchen}
                            disabled={isLeaving}
                        >
                            {#if isLeaving}Leaving...{:else}Yes, Leave Kitchen{/if}
                        </button>
                    </div>
                </div>
            </div>
        {/if}
    </div>
{:else}
    <!-- NON-MEMBER VIEWS: Wrap in dashboard-container -->
    <div class="dashboard-container">
        {#if data.status === "admin"}
            <header class="dashboard-header">
                <h1>Welcome back, {username}!</h1>
                <p>
                    Manage your kitchens or jump straight into a shared basket.
                </p>
            </header>

            {#if data.kitchens && data.kitchens.length > 0}
                <div class="kitchen-grid">
                    {#each data.kitchens as adminKitchen (adminKitchen.id)}
                        <div class="kitchen-card">
                            <a
                                href="/kitchens/{adminKitchen.id}"
                                class="card-content-link"
                            >
                                <div class="card-content">
                                    <div class="card-icon-bg">🏠</div>
                                    <span class="kitchen-name"
                                        >{adminKitchen.name}</span
                                    >
                                    {#if adminKitchen.active_order}
                                        <div class="info-tag delivery">
                                            <span
                                                >🚚 Next Delivery: {formatDate(
                                                    adminKitchen.active_order
                                                        .delivery_at,
                                                )}</span
                                            >
                                        </div>
                                    {:else}
                                        <div class="info-tag schedule-needed">
                                            <span>✏️ No schedule set</span>
                                        </div>
                                    {/if}
                                </div>
                            </a>

                            <div class="card-footer">
                                <div class="member-avatars">
                                    {#each adminKitchen.members.slice(0, 5) as member (member.id)}
                                        <div
                                            class="avatar"
                                            title={member.username}
                                        >
                                            {#if member.profile_picture_url}
                                                <img
                                                    src="{baseURL}{member.profile_picture_url}"
                                                    alt={member.username}
                                                />
                                            {:else}
                                                <span
                                                    >{member.username
                                                        .charAt(0)
                                                        .toUpperCase()}</span
                                                >
                                            {/if}
                                        </div>
                                    {/each}
                                    {#if adminKitchen.members.length > 5}
                                        <div class="avatar more">
                                            +{adminKitchen.members.length - 5}
                                        </div>
                                    {/if}
                                </div>

                                <button
                                    class="btn btn-action"
                                    on:click={() =>
                                        goToSharedCart(adminKitchen.id)}
                                    disabled={isNavigating[adminKitchen.id]}
                                >
                                    {isNavigating[adminKitchen.id]
                                        ? "Opening..."
                                        : "Go to Cart"}
                                </button>
                            </div>
                        </div>
                    {/each}
                </div>
            {:else}
                <div class="no-kitchens-prompt">
                    <h2>Let's get your first kitchen set up!</h2>
                    <p>
                        Create a kitchen to start inviting your flatmates and
                        organizing your group orders.
                    </p>
                    <a href="/kitchens/create" class="btn btn-create-large"
                        >✨ Create Your First Kitchen</a
                    >
                </div>
            {/if}

            {#if data.kitchens && data.kitchens.length > 0}
                <div class="create-action">
                    <a href="/kitchens/create" class="btn btn-create-subtle"
                        >+ Add Another Kitchen</a
                    >
                </div>
            {/if}
        {/if}

        {#if data.status === "member_no_kitchen"}
            <div class="welcome-message center-align">
                <h1>Welcome to OrderTogether!</h1>
                <p>
                    You're all set! Just use an invite link from your Kitchen
                    Admin to join their kitchen.
                </p>
                <form
                    class="invite-link-form"
                    on:submit|preventDefault={joinKitchen}
                >
                    <input
                        type="text"
                        placeholder="Paste invite link here"
                        bind:value={inviteLink}
                        class="invite-input"
                        required
                    />
                    <button type="submit" class="btn btn-join">
                        Join Kitchen
                    </button>
                </form>
                {#if joinError}
                    <div class="invite-error">{joinError}</div>
                {/if}
            </div>
        {/if}
    </div>
{/if}

<style>
    :root {
        --brand-primary: #10b981;
        --brand-secondary: #3b82f6;
        --brand-gradient: linear-gradient(
            45deg,
            var(--brand-primary),
            var(--brand-secondary)
        );
        --text-dark: #1a202c;
        --text-light: #4a5568;
        --bg-light: #f7fafc;
        --border-color: #e2e8f0;
        --font-family: "Poppins", -apple-system, BlinkMacSystemFont, "Segoe UI",
            Roboto, Helvetica, Arial, sans-serif;
    }
    @keyframes breathing-gradient {
        0% {
            background-position: 0% 50%;
        }
        50% {
            background-position: 100% 50%;
        }
        100% {
            background-position: 0% 50%;
        }
    }
    .dashboard-container {
        font-family: var(--font-family);
        max-width: 1200px;
        margin: 2rem auto;
        padding: 2rem; /* Default padding for other states */
        border-radius: 24px; /* Default rounding for other states */
    }

    .dashboard-header {
        text-align: center;
        margin-bottom: 3rem;
    }
    h1 {
        font-size: 2.75rem;
        font-weight: 800;
        color: var(--text-dark);
        margin-bottom: 0.5rem;
    }
    h2 {
        color: var(--text-dark);
    }
    p {
        color: var(--text-light);
        font-size: 1.1rem;
        max-width: 550px;
        margin-left: auto;
        margin-right: auto;
    }
    .kitchen-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
        gap: 2rem;
    }
    .kitchen-card {
        display: flex;
        flex-direction: column;
        background: white;
        border-radius: 20px;
        text-decoration: none;
        color: inherit;
        overflow: hidden;
        border: 1px solid var(--border-color);
        box-shadow:
            0 4px 6px -1px rgba(0, 0, 0, 0.05),
            0 2px 4px -2px rgba(0, 0, 0, 0.05);
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
    }
    .kitchen-card:hover {
        transform: translateY(-5px);
        box-shadow:
            0 20px 25px -5px rgba(0, 0, 0, 0.1),
            0 8px 10px -6px rgba(0, 0, 0, 0.1);
    }
    .card-content-link {
        text-decoration: none;
        color: inherit;
        flex-grow: 1;
        display: flex;
        flex-direction: column;
    }
    .card-content {
        padding: 1.5rem;
        text-align: center;
        flex-grow: 1;
    }
    .card-icon-bg {
        font-size: 2.5rem;
        line-height: 1;
        background-image: var(--brand-gradient);
        width: 64px;
        height: 64px;
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 1rem;
        color: white;
    }
    .kitchen-name {
        font-size: 1.4rem;
        font-weight: 600;
        color: var(--text-dark);
    }
    .info-tag {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.875rem;
        font-weight: 500;
        padding: 0.25rem 0.75rem;
        border-radius: 99px;
        margin-top: 1rem;
    }
    .delivery {
        background-color: #ecfdf5;
        color: #065f46;
    }
    .schedule-needed {
        background-color: #fffbeb;
        color: #b45309;
    }
    .card-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 1rem 1.5rem;
        background-color: var(--bg-light);
        border-top: 1px solid var(--border-color);
    }
    .member-avatars {
        display: flex;
    }
    .avatar {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        background-color: #e0e7ff;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        color: #4338ca;
        border: 2px solid white;
        margin-left: -12px;
        overflow: hidden;
        flex-shrink: 0;
    }
    .avatar img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    .avatar:first-child {
        margin-left: 0;
    }
    .avatar.more {
        background-color: #e5e7eb;
        color: #4b5563;
    }
    .no-kitchens-prompt {
        text-align: center;
        padding: 4rem 2rem;
        background: white;
        border-radius: 20px;
    }
    .no-kitchens-prompt h2 {
        font-size: 1.8rem;
        color: var(--text-dark);
    }
    .btn {
        border: none;
        cursor: pointer;
    }
    .btn-create-large {
        display: inline-block;
        padding: 1rem 2rem;
        border-radius: 12px;
        font-weight: 700;
        text-decoration: none;
        background-image: var(--brand-gradient);
        color: white;
        font-size: 1.1rem;
        margin-top: 1.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }
    .btn-create-large:hover {
        transform: translateY(-3px);
        box-shadow: 0 7px 20px rgba(0, 0, 0, 0.15);
    }
    .create-action {
        text-align: center;
        margin-top: 3rem;
    }
    .btn-create-subtle {
        background: none;
        font-weight: 600;
        color: var(--brand-secondary);
        text-decoration: none;
        font-size: 1.1rem;
    }
    .welcome-message.center-align {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        min-height: 300px;
        background: var(--bg-light);
    }
    .invite-link-form {
        margin-top: 2rem;
        display: flex;
        gap: 1rem;
        justify-content: center;
        align-items: center;
        flex-wrap: wrap;
    }
    .invite-input {
        padding: 0.75rem 1rem;
        border-radius: 8px;
        border: 1px solid var(--border-color);
        font-size: 1rem;
        min-width: 260px;
        max-width: 350px;
        flex: 1 1 200px;
    }
    .btn-join {
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        background: var(--brand-gradient);
        color: white;
        font-weight: 600;
        border: none;
        cursor: pointer;
        font-size: 1rem;
        transition: box-shadow 0.2s;
        box-shadow: 0 2px 8px rgba(16, 185, 129, 0.08);
    }
    .btn-join:hover {
        box-shadow: 0 4px 16px rgba(59, 130, 246, 0.12);
    }
    .invite-error {
        color: #dc2626;
        margin-top: 1rem;
        font-weight: 500;
    }
    .btn-danger {
        background-color: #ef4444;
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 12px;
        font-weight: 600;
        font-size: 1rem;
        text-decoration: none;
        display: inline-block;
        transition: all 0.2s ease-in-out;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .btn-danger:hover {
        background-color: #dc2626;
        transform: translateY(-2px);
        box-shadow: 0 7px 10px rgba(0, 0, 0, 0.15);
    }
    .member-view-active .card {
        margin-bottom: 2rem;
        background: rgba(255, 255, 255, 0.6);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.1);
        transition:
            transform 0.3s ease,
            box-shadow 0.3s ease;
    }
    .member-view-active .card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.15);
    }
    .member-view-active .page-header {
        margin-bottom: 2.5rem;
        text-align: center;
    }
    .member-view-active .page-header h1 {
        font-size: 3rem;
        color: #2c3e50;
        text-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
    .member-view-active .page-header .subtitle {
        font-size: 1.2rem;
        color: #556270;
    }
    .member-view-active .content-area {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
        gap: 2.5rem;
    }
    .member-view-active .actions-footer {
        margin-top: 2rem;
        text-align: center;
    }
    .member-view-active .member-list {
        display: flex;
        flex-direction: column;
        gap: 1.5rem;
        margin-top: 1.5rem;
        margin-bottom: 1.5rem;
    }
    .member-view-active .member-item {
        display: flex;
        align-items: center;
        gap: 1.25rem;
        background: rgba(255, 255, 255, 0.7);
        border-radius: 16px;
        padding: 1rem 1.5rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        transition:
            transform 0.25s ease-out,
            box-shadow 0.25s ease-out;
        cursor: pointer;
    }
    .member-view-active .member-item:hover {
        transform: scale(1.03);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
    }
    .member-view-active .member-item .avatar {
        width: 50px;
        height: 50px;
    }
    .member-view-active .member-info {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    .member-view-active .member-name {
        font-weight: 600;
        font-size: 1.15rem;
        color: #2c3e50;
    }
    .member-view-active .admin-badge {
        font-size: 0.8rem;
        background: #e0e7ff;
        color: #4338ca;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-weight: 700;
    }
    .settings-link {
        font-weight: 600;
        color: var(--text-light);
        text-decoration: none;
    }
    .settings-link:hover {
        text-decoration: underline;
    }
    .status-active,
    .status-inactive {
        margin-bottom: 1.5rem;
        font-size: 1rem;
        color: var(--text-light);
    }
    .modal-backdrop {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.5);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 100;
    }
    .modal-content {
        background: white;
        padding: 2rem;
        border-radius: 16px;
        width: 90%;
        max-width: 500px;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.3);
    }
    .modal-content h2 {
        margin-top: 0;
    }
    .link-box {
        display: flex;
        margin-top: 1rem;
    }
    .link-box input {
        flex-grow: 1;
        border: 1px solid var(--border-color);
        padding: 0.5rem;
        border-radius: 8px 0 0 8px;
    }
    .link-box button {
        padding: 0.5rem 1rem;
        border-radius: 0 8px 8px 0;
        background: var(--brand-secondary);
        color: white;
        font-weight: 600;
    }
    .btn-close,
    .modal-buttons {
        margin-top: 1.5rem;
        display: flex;
        justify-content: flex-end;
        gap: 1rem;
    }
    .btn-secondary {
        background-color: #e5e7eb;
        color: #1f2937;
        padding: 0.75rem 1.5rem;
        border-radius: 12px;
        font-weight: 600;
    }
    .btn-primary-gradient {
        display: inline-block;
        width: 100%;
        padding: 1rem 1.5rem;
        border-radius: 16px;
        font-weight: 700;
        text-decoration: none;
        background-image: var(--brand-gradient);
        color: white;
        font-size: 1.1rem;
        margin-top: 1rem;
        border: none;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }
    .btn-primary-gradient:hover:not(:disabled) {
        transform: translateY(-3px);
        box-shadow: 0 7px 20px rgba(0, 0, 0, 0.15);
    }
    .btn-primary-gradient:disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }
    .member-view-active .card h2 {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        font-size: 1.5rem;
    }
    .btn-action {
        padding: 0.5rem 1rem;
        font-size: 0.875rem;
        font-weight: 600;
        color: var(--brand-secondary);
        text-decoration: none;
        font-size: 1.1rem;
    }
    .welcome-message.center-align {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
    }
    .invite-link-form {
        margin-top: 2rem;
        display: flex;
        gap: 1rem;
        justify-content: center;
        align-items: center;
        flex-wrap: wrap;
    }
    .invite-input {
        padding: 0.75rem 1rem;
        border-radius: 8px;
        transition: background-color 0.2s;
    }
    .btn-action:hover {
        background-color: #2563eb;
    }
</style>
