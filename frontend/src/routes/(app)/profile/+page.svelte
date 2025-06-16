<script>
    import { auth } from "$lib/authStore.js";
    import { baseURL } from "$lib/constants";
    import { onMount } from "svelte";

    let profile = null;
    let isLoading = true;
    let error = null;
    let successMessage = "";

    onMount(() => {
        fetchProfile();
    });

    async function fetchProfile() {
        isLoading = true;
        try {
            const response = await fetch(`${baseURL}/api/auth/profile/`, {
                credentials: "include",
            });
            if (!response.ok) throw new Error("Could not load profile.");
            profile = await response.json();
        } catch (err) {
            error = err.message;
        }
        isLoading = false;
    }

    async function handlePictureUpload(e) {
        const file = e.target.files[0];
        if (!file) return;

        isLoading = true;
        error = null;
        successMessage = "";

        const formData = new FormData();
        formData.append("profile_picture", file);

        const csrfToken = $auth.csrfToken;

        try {
            const response = await fetch(
                `${baseURL}/api/auth/profile/upload-picture/`,
                {
                    method: "PATCH", // Use PATCH to update partially
                    headers: { "X-CSRFToken": csrfToken },
                    credentials: "include",
                    body: formData,
                },
            );
            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.detail || "Upload failed.");
            }
            // Success, refetch profile to show new image
            await fetchProfile();
            successMessage = "Profile picture updated!";
        } catch (err) {
            error = err.message;
        }
        isLoading = false;
    }
</script>

<svelte:head>
    <title>Your Profile</title>
</svelte:head>

<div class="page-container">
    {#if isLoading}
        <p>Loading profile...</p>
    {:else if error}
        <p class="error-message">{error}</p>
    {:else if profile}
        <div class="profile-card">
            {#if profile.profile_picture_url}
                <img
                    src="{baseURL}{profile.profile_picture_url}"
                    alt="Profile of {profile.username}"
                    class="profile-img"
                />
            {:else}
                <div class="profile-img-placeholder">
                    {profile.username.charAt(0).toUpperCase()}
                </div>
            {/if}

            <h2>{profile.username}</h2>
            <span class="role-badge">{profile.role}</span>

            <div class="upload-section">
                <label for="picture-upload">Update Profile Picture</label>
                <button
                    class="btn"
                    on:click={() =>
                        document.getElementById("picture-upload").click()}
                >
                    Choose File
                </button>
                <input
                    type="file"
                    id="picture-upload"
                    on:change={handlePictureUpload}
                    accept="image/png, image/jpeg"
                    hidden
                />
            </div>

            {#if successMessage}
                <p class="success-message">{successMessage}</p>
            {/if}
        </div>
    {/if}
</div>

<style>
    .page-container {
        display: flex;
        justify-content: center;
        padding-top: 4rem;
    }
    .profile-card {
        background: white;
        padding: 2rem;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.08);
        width: 100%;
        max-width: 400px;
    }
    .profile-img {
        width: 120px;
        height: 120px;
        border-radius: 50%;
        object-fit: cover;
        margin: 0 auto 1rem;
    }
    .profile-img-placeholder {
        width: 120px;
        height: 120px;
        border-radius: 50%;
        background-color: #e0e7ff;
        color: #4338ca;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 3rem;
        font-weight: bold;
        margin: 0 auto 1rem;
    }
    h2 {
        margin: 0 0 0.25rem;
    }
    .role-badge {
        background: #dbeafe;
        color: #1e40af;
        padding: 0.25rem 0.75rem;
        border-radius: 99px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .upload-section {
        margin-top: 2rem;
        border-top: 1px solid #f1f5f9;
        padding-top: 1.5rem;
    }
    .upload-section label {
        font-weight: 500;
        display: block;
        margin-bottom: 0.5rem;
    }
    .success-message {
        color: green;
        margin-top: 1rem;
    }
    .btn {
        display: inline-block;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        text-align: center;
        text-decoration: none;
        background-image: linear-gradient(45deg, #10b981, #3b82f6);
        color: #fff;
        border: none;
        cursor: pointer;
        transition:
            background 0.3s ease,
            box-shadow 0.2s ease;
    }
    .btn:hover {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
</style>
