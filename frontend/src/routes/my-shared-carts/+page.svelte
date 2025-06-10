<script>
    import { onMount } from "svelte";

    // Sample shared carts data - replace with actual API call to your Django backend
    let sharedCarts = [
        {
            id: 1,
            name: "Cart 1",
            orderDate: "2025-05-30",
            currentTotal: 78.45,
            hasFreeDelivery: true,
            yourContribution: 31.22,
            status: "active",
            partnerCount: 3,
        },
        {
            id: 2,
            name: "Cart 3",
            orderDate: "2025-06-01",
            currentTotal: 89.67,
            hasFreeDelivery: true,
            yourContribution: 24.0,
            status: "pending",
            partnerCount: 2,
        },
        {
            id: 3,
            name: "Cart 5",
            orderDate: "2025-06-02",
            currentTotal: 56.33,
            hasFreeDelivery: false,
            yourContribution: 18.5,
            status: "ordered",
            partnerCount: 4,
        },
        {
            id: 4,
            name: "Cart 2",
            orderDate: "2025-06-03",
            currentTotal: 42.89,
            hasFreeDelivery: true,
            yourContribution: 15.75,
            status: "delivered",
            partnerCount: 2,
        },
    ];

    function formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
            year: "numeric",
        });
    }

    function getStatusColor(status) {
        switch (status) {
            case "active":
                return "text-blue-600 bg-blue-100";
            case "pending":
                return "text-orange-600 bg-orange-100";
            case "ordered":
                return "text-purple-600 bg-purple-100";
            case "delivered":
                return "text-green-600 bg-green-100";
            default:
                return "text-gray-600 bg-gray-100";
        }
    }

    function getStatusText(status) {
        switch (status) {
            case "active":
                return "Active";
            case "pending":
                return "Pending";
            case "ordered":
                return "Ordered";
            case "delivered":
                return "Delivered";
            default:
                return "Unknown";
        }
    }

    function handleViewCart(cartId) {
        console.log("Viewing shared cart:", cartId);
        alert(`Viewing shared cart ${cartId} details...`);
        // Navigate to cart details page
        // window.location.href = `/shared-cart/${cartId}`;
    }

    function handleModifyCart(cartId) {
        console.log("Modifying cart:", cartId);
        alert(`Modifying your items in cart ${cartId}...`);
        // Navigate to modify cart page
        // window.location.href = `/modify-cart/${cartId}`;
    }
</script>

<div class="min-h-screen bg-gray-50 pb-20">
    <!-- Header -->
    <div class="bg-white shadow-sm sticky top-0 z-10">
        <div class="px-4 py-4">
            <div class="flex items-center justify-between">
                <button class="p-2 -ml-2">
                    <svg
                        class="w-6 h-6"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                    >
                        <path
                            stroke-linecap="round"
                            stroke-linejoin="round"
                            stroke-width="2"
                            d="M15 19l-7-7 7-7"
                        />
                    </svg>
                </button>
                <h1 class="text-lg font-semibold text-gray-900">
                    Shared Carts
                </h1>
                <div class="w-6"></div>
            </div>
        </div>
    </div>

    <!-- Instructions -->
    <div class="px-4 py-4">
        <p class="text-sm text-gray-600 text-center">
            Your active shared deliveries with flatmates
        </p>
    </div>

    <!-- Shared Carts List -->
    <div class="px-4 space-y-4">
        {#each sharedCarts as cart (cart.id)}
            <div
                class="bg-white rounded-xl shadow-sm p-4 transition-all duration-200 hover:shadow-md"
            >
                <!-- Header Row -->
                <div class="flex items-center justify-between mb-3">
                    <div class="flex items-center space-x-3">
                        <div
                            class="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center"
                        >
                            <svg
                                class="w-5 h-5 text-blue-600"
                                fill="none"
                                stroke="currentColor"
                                viewBox="0 0 24 24"
                            >
                                <path
                                    stroke-linecap="round"
                                    stroke-linejoin="round"
                                    stroke-width="2"
                                    d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
                                />
                            </svg>
                        </div>
                        <div>
                            <h3 class="text-base font-medium text-gray-900">
                                {cart.name}
                            </h3>
                            <p class="text-xs text-gray-500">
                                Sharing with {cart.partnerCount} flatmate{cart.partnerCount !==
                                1
                                    ? "s"
                                    : ""}
                            </p>
                        </div>
                    </div>
                    <div class="text-right">
                        <div
                            class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium {getStatusColor(
                                cart.status,
                            )} mb-1"
                        >
                            {getStatusText(cart.status)}
                        </div>
                        <p class="text-xs text-gray-500">
                            {formatDate(cart.orderDate)}
                        </p>
                    </div>
                </div>

                <!-- Details Row -->
                <div class="grid grid-cols-3 gap-4 mb-4">
                    <!-- Your Contribution -->
                    <div class="text-center">
                        <p class="text-xs text-gray-500 mb-1">Your Share</p>
                        <p class="text-lg font-semibold text-gray-900">
                            ${cart.yourContribution.toFixed(2)}
                        </p>
                    </div>

                    <!-- Total Amount -->
                    <div class="text-center">
                        <p class="text-xs text-gray-500 mb-1">Total Cart</p>
                        <p class="text-lg font-semibold text-gray-900">
                            ${cart.currentTotal.toFixed(2)}
                        </p>
                    </div>

                    <!-- Free Delivery -->
                    <div class="text-center">
                        <p class="text-xs text-gray-500 mb-1">Free Delivery</p>
                        <div class="flex items-center justify-center">
                            {#if cart.hasFreeDelivery}
                                <div
                                    class="flex items-center space-x-1 text-green-600"
                                >
                                    <svg
                                        class="w-4 h-4"
                                        fill="none"
                                        stroke="currentColor"
                                        viewBox="0 0 24 24"
                                    >
                                        <path
                                            stroke-linecap="round"
                                            stroke-linejoin="round"
                                            stroke-width="2"
                                            d="M5 13l4 4L19 7"
                                        />
                                    </svg>
                                    <span class="text-sm font-medium">Yes</span>
                                </div>
                            {:else}
                                <div
                                    class="flex items-center space-x-1 text-red-500"
                                >
                                    <svg
                                        class="w-4 h-4"
                                        fill="none"
                                        stroke="currentColor"
                                        viewBox="0 0 24 24"
                                    >
                                        <path
                                            stroke-linecap="round"
                                            stroke-linejoin="round"
                                            stroke-width="2"
                                            d="M6 18L18 6M6 6l12 12"
                                        />
                                    </svg>
                                    <span class="text-sm font-medium">No</span>
                                </div>
                            {/if}
                        </div>
                    </div>
                </div>

                <!-- Action Buttons -->
                <div class="flex space-x-3">
                    <button
                        class="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-700 font-medium py-3 px-4 rounded-lg transition-colors duration-200"
                        on:click={() => handleViewCart(cart.id)}
                    >
                        View Details
                    </button>
                    {#if cart.status === "active" || cart.status === "pending"}
                        <button
                            class="flex-1 bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200 shadow-sm"
                            on:click={() => handleModifyCart(cart.id)}
                        >
                            Modify Items
                        </button>
                    {:else}
                        <button
                            class="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors duration-200 shadow-sm"
                            on:click={() => handleViewCart(cart.id)}
                        >
                            View Order
                        </button>
                    {/if}
                </div>
            </div>
        {/each}

        {#if sharedCarts.length === 0}
            <div class="text-center py-12">
                <div
                    class="w-24 h-24 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center"
                >
                    <svg
                        class="w-12 h-12 text-gray-400"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                    >
                        <path
                            stroke-linecap="round"
                            stroke-linejoin="round"
                            stroke-width="2"
                            d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
                        />
                    </svg>
                </div>
                <h3 class="text-lg font-medium text-gray-900 mb-2">
                    No shared carts yet
                </h3>
                <p class="text-gray-500 mb-4">
                    Join a shopping cart with your flatmates to start sharing
                    deliveries
                </p>
                <button
                    class="bg-green-600 hover:bg-green-700 text-white font-semibold py-3 px-6 rounded-lg transition-colors duration-200"
                >
                    Browse Carts
                </button>
            </div>
        {/if}
    </div>
</div>

<style>
    /* Additional custom styles if needed */
</style>
