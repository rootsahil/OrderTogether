<script>
    import { goto } from "$app/navigation";

    function handleRegister() {
        goto("/register");
    }

    function handleLogin() {
        goto("/login");
    }
</script>

<div class="min-h-screen flex items-center justify-center bg-gray-50">
    <div class="w-full max-w-sm">
        <div class="bg-white p-8 rounded-2xl shadow-xl text-center">
            <h1 class="text-2xl font-bold text-gray-900 mb-4">Welcome!</h1>
            <p class="mb-8 text-gray-700">Please choose an option below.</p>
            <div class="space-y-4">
                <button
                    class="w-full bg-indigo-600 text-white font-semibold py-3 rounded-lg transition hover:bg-indigo-700"
                    on:click={handleRegister}
                >
                    Register
                </button>
                <button
                    class="w-full bg-white border-2 border-indigo-600 text-indigo-600 font-semibold py-3 rounded-lg transition hover:bg-indigo-50"
                    on:click={handleLogin}
                >
                    I have an account
                </button>
            </div>
        </div>
    </div>
</div>
