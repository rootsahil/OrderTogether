<script lang="ts">
    import Icon from "@iconify/svelte";
    import { goto } from '$app/navigation';
    import { auth, loginUser } from '$lib/authStore.js';
    import { onMount } from 'svelte';

    let username = "";
    let password = "";
    let isLoading = false;
    let errorMessage = "";
    let selectedRole: "MEMBER" | "ADMIN" | null = null;

    function handleRoleSelect(role: "MEMBER" | "ADMIN") {
        selectedRole = role;
    }

    // Redirect if already logged in
    onMount(() => {
        if (!$auth.isLoading && $auth.isAuthenticated) {
            goto('/');
        }
    });

    async function handleSubmit() {
        isLoading = true;
        errorMessage = '';
        const result = await loginUser(username, password); // Logic is the same regardless of theme
        if (!result.success) {
            errorMessage = result.error || 'Login failed.';
        }
        isLoading = false;
    }

</script>

<div class="min-h-screen flex items-center justify-center bg-gray-50">
    <div class="w-full max-w-sm">
        <div class="bg-white p-8 rounded-2xl shadow-xl text-center">
            {#if !selectedRole}
                <h2 class="text-2xl font-bold text-gray-900 mb-6">
                    Log in as:
                </h2>
                <div class="space-y-4">
                    <button
                        class="w-full bg-white border-2 border-indigo-600 text-indigo-600 font-semibold py-3 rounded-lg flex items-center justify-center gap-2 transition hover:bg-indigo-50"
                        on:click={() => handleRoleSelect("ADMIN")}
                    >
                        <span class="inline-block align-middle">
                            <Icon
                                icon="mdi:shield-crown-outline"
                                width="24"
                                height="24"
                                class="text-indigo-600"
                            />
                        </span>
                        Kitchen Admin
                    </button>
                    <button
                        class="w-full bg-white border-2 border-indigo-600 text-indigo-600 font-semibold py-3 rounded-lg flex items-center justify-center gap-2 transition hover:bg-indigo-50"
                        on:click={() => handleRoleSelect("MEMBER")}
                    >
                        <span class="inline-block align-middle">
                            <Icon
                                icon="material-symbols:chef-hat-outline-rounded"
                                width="24"
                                height="24"
                                class="text-indigo-600"
                            />
                        </span>
                        Kitchen Member
                    </button>
                </div>
            {:else}
                <h2 class="text-2xl font-bold text-gray-900 mb-2">Login</h2>
                <div class="mb-6 flex items-center justify-center gap-2">
                    {#if selectedRole === "ADMIN"}
                        <Icon
                            icon="mdi:shield-crown-outline"
                            width="24"
                            height="24"
                            class="text-indigo-600"
                        />
                        <span class="font-semibold text-indigo-600"
                            >Kitchen Admin</span
                        >
                    {:else if selectedRole === "MEMBER"}
                        <Icon
                            icon="material-symbols:chef-hat-outline-rounded"
                            width="24"
                            height="24"
                            class="text-indigo-600"
                        />
                        <span class="font-semibold text-indigo-600"
                            >Kitchen Member</span
                        >
                    {/if}
                </div>
                <form on:submit|preventDefault={handleSubmit} class="space-y-4">
                    <input
                        bind:value={username}
                        type="text"
                        placeholder="Username"
                        required
                        class="w-full px-4 py-3 border rounded-lg"
                    />
                    <input
                        bind:value={password}
                        type="password"
                        placeholder="Password"
                        required
                        class="w-full px-4 py-3 border rounded-lg"
                    />
                    <button
                        type="submit"
                        class="w-full bg-indigo-600 text-white font-semibold py-3 rounded-lg !mt-6"
                    >
                        Login
                    </button>
                </form>
            {/if}
        </div>
    </div>
</div>
