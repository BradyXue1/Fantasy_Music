
<template>
    <div class="container mx-auto p-4">
        <h1 class="text-2xl font-bold mb-4">Waiver Wire</h1>

        <!-- Loading & Error States -->
        <div v-if="loading" class="text-center py-4">
            Loading...
        </div>

        <div v-if="error" class="text-red-500 mb-4">
            {{ error }}
        </div>

        <!-- Genre Selection -->
        <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2 mb-6">
            <button
                v-for="g in genres"
                :key="g"
                @click="genre = g; fetchWaiver()"
                :class="[
                    'p-3 rounded border-2 text-left',
                    genre === g
                        ? 'border-blue-500 bg-blue-100'
                        : 'border-gray-300 hover:border-blue-300'
                ]"
            >
                <div class="font-semibold">{{ g }}</div>
            </button>
        </div>

        <!-- Waiver Wire Table -->
        <table
            v-if="waiver.length"
            style="margin-left: auto; margin-right: auto;"
            class="w-full border"
        >
            <thead class="bg-gray-100">
                <tr>
                    <th style="max-width: 120px; word-wrap: break-word;" class="border p-2">
                        Name
                    </th>
                    <th style="padding: 5px;" class="border p-2">
                        Week {{ week }} Score
                    </th>
                    <th style="padding: 5px;" class="border p-2">
                        Total Score
                    </th>
                    <th style="padding: 5px;" class="border p-2">
                        Claim
                    </th>
                </tr>
            </thead>

            <tbody>
                <tr
                    v-for="artist in waiver"
                    :key="artist.artist_id"
                    class="border"
                >
                    <td style="max-width:120px; word-wrap: break-word;" class="border p-2">
                        {{ artist.artist_name }}
                    </td>

                    <td style="padding: 5px;" class="border p-2">
                        {{ artist.week_score }}
                    </td>

                    <td style="padding: 5px;" class="border p-2">
                        {{ artist.total_score }}
                    </td>

                    <!-- Claim Waiver -->
                    <td class="border p-3 text-center relative">
                        <div class="relative inline-block">
                            <button
                                @click="toggleClaimDropdown(artist.artist_id)"
                                class="bg-green-600 hover:bg-green-700 text-white rounded p-2 text-sm"
                            >
                                Claim Waiver
                            </button>

                            <div
                                v-if="claimDropdown === artist.artist_id"
                                class="absolute right-0 mt-1 bg-white border rounded shadow-lg z-30 p-3 w-56"
                            >
                                <label class="block text-sm font-semibold mb-1">
                                    Team ID
                                </label>

                                <input
                                    v-model.number="claimTeamId"
                                    type="number"
                                    min="1"
                                    placeholder="Enter Team ID"
                                    class="border rounded p-2 w-full mb-3"
                                />

                                <label class="block text-sm font-semibold mb-1">
                                    Artist ID to Drop (Optional)
                                </label>

                                <input
                                    v-model.number="dropArtistId"
                                    type="number"
                                    min="1"
                                    placeholder="Leave blank if none"
                                    class="border rounded p-2 w-full mb-3"
                                />

                                <button
                                    @click="claimWaiver(artist.artist_id)"
                                    :disabled="!claimTeamId || claimTeamId < 1"
                                    class="bg-green-600 hover:bg-green-700 disabled:bg-gray-400 text-white rounded p-2 w-full text-sm"
                                >
                                    Confirm Claim
                                </button>
                            </div>
                        </div>
                    </td>
                </tr>
            </tbody>
        </table>

        <div
            v-else-if="!loading"
            class="text-center py-8 text-gray-500"
        >
            No artists available on the waiver wire for this genre.
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

// Data
const waiver = ref([])
const week = ref(1)
const genre = ref('Hot-100')

const genres = ref([
    'Hot-100',
    'Hip-Hop',
    'Pop',
    'Country',
    'Latin'
])

const loading = ref(true)
const error = ref(null)

// Claim Dropdown
const claimDropdown = ref(null)
const claimTeamId = ref(null)
const dropArtistId = ref(null)

// Toggle Claim Dropdown
const toggleClaimDropdown = (artistId) => {
    claimDropdown.value =
        claimDropdown.value === artistId ? null : artistId

    claimTeamId.value = null
    dropArtistId.value = null
}

// Fetch Waiver Wire
const fetchWaiver = async () => {
    try {
        loading.value = true
        error.value = null
        waiver.value = []

        const response = await api.get('/waivers', {
            params: {
                genre: genre.value,
                week: week.value
            }
        })

        waiver.value = response.data

    } catch (err) {
        error.value = 'Failed to load waiver wire'
        console.error(err)

    } finally {
        loading.value = false
    }
}

// Claim Waiver
const claimWaiver = async (artist_id) => {
    if (!claimTeamId.value || claimTeamId.value < 1) {
        error.value = 'Please enter a valid Team ID'
        return
    }

    try {
        error.value = null

        const response = await api.post('/waivers/claim', {
            team_id: Number(claimTeamId.value),
            claim_artist_ids: [artist_id],
            drop_artist_ids:
                dropArtistId.value != null && dropArtistId.value !== ''
                    ? [Number(dropArtistId.value)]
                    : []
        })

        console.log(response.data)

        // Reset dropdown
        claimDropdown.value = null
        claimTeamId.value = null
        dropArtistId.value = null

        // Refresh waiver wire
        await fetchWaiver()

    } catch (err) {
        error.value =
            err.response?.data?.detail || 'Failed to claim artist'

        console.error('Failed to claim artist:', err)
    }
}

// Initial Load
onMounted(async () => {
    await fetchWaiver()
})
</script>
