<script lang="ts">
    import Icon from "@iconify/svelte";

    let username = "";
    let email = "";
    let password = "";
    let selectedRole: "MEMBER" | "ADMIN" | null = null;

    function handleRoleSelect(role: "MEMBER" | "ADMIN") {
        selectedRole = role;
    }

    function handleSubmit() {
        // auth.register(username, email, password, selectedRole);
    }
</script>

<div class="min-h-screen flex items-center justify-center bg-gray-50">
    <div class="w-full max-w-sm">
        <div class="bg-white p-8 rounded-2xl shadow-xl text-center">
            {#if !selectedRole}
                <h2 class="text-2xl font-bold text-gray-900 mb-6">
                    Register as:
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
                <h2 class="text-2xl font-bold text-gray-900 mb-2">
                    Create Account
                </h2>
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
                        bind:value={email}
                        type="email"
                        placeholder="Email"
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
                        >Register</button
                    >
                </form>
            {/if}
        </div>
    </div>
</div>
