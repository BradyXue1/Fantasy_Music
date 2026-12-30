<template>
    <div class="container mx-auto p-4">
        <h1 class="text-2xl font-bold mb-6">Artist Search</h1>
        <!-- Artist Search Input -->
        <div class="mb-6">
            <h2 class="text-lg font-semibold mb-3">Search Artist</h2>
            <div class="mb-4">
                <label class="block mb-2">Artist Name:</label>
                <input 
                    v-model="artistName" 
                    type="text" 
                    placeholder="Enter Artist Name"
                    @keyup.enter="fetchArtist"
                    class="border p-2 w-32"
                />
            </div>
        </div>

    <!-- Loading & Error States -->
    <div v-if="loading" class="text-center py-8">
        <div class="text-lg text-gray-600">Loading artist...</div>
    </div>
    <div v-if="error" class="bg-red-100 border border-red-400 text-red-700 p-4 rounded mb-4">
        {{ error }}
    </div>

    <!-- Artist Table -->
    <div v-if="artist && scores.length" class="overflow-x-auto">
        <div class="bg-gray-50 p-4 mb-4 rounded border border-gray-300">
            <div class="grid grid-cols-3 gap-4">
                <div>
                    <p class="text-sm text-gray-600">Current Team: {{ artist.current_team.team_name }}</p>
                </div>
                <div>
                    <p class="text-sm text-gray-600">Current Genre: {{ artist.current_genre }}</p>
                </div>
            </div>
        </div>
        <div style="display: flex; justify-content: center;">
            <table class="w-full border-collapse border border-gray-300">
                <thead class="bg-gray-800 text-white">
                    <tr>
                        <th class="border p-3 text-left">Week</th>
                        <th class="border p-3 text-left">Hot 100 Score</th>
                        <th class="border p-3 text-left">Hip Hop Score</th>
                        <th class="border p-3 text-right">Pop Score</th>
                        <th class="border p-3 text-right">Country Score</th>
                        <th class="border p-3 text-right">Pop Score</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="score in scores" :key="scores.week" class="hover:bg-gray-50">
                        <td class="border p-3">{{ score.week }}</td>
                        <td class="border p-3">{{ score.hot_100_score || 0}}</td>
                        <td class="border p-3">{{ score.hiphop_score || 0}}</td>
                        <td class="border p-3">{{ score.pop_score || 0}}</td>
                        <td class="border p-3">{{ score.country_score || 0}}</td>
                        <td class="border p-3">{{ score.latin_score || 0}}</td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>

    <div v-else-if="!loading && artistName" class="text-center py-8 text-gray-500">
    No artists found for this team
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { api } from '../api'

const artistName = ref('')
const artist=ref(null)
const scores=ref([])
const loading = ref(false)
const error = ref(null)

const fetchArtist = async() => {
    if (!artistName.value.trim()) {  
        error.value = 'Please enter an artist name'
        return
    }
    loading.value = true
    error.value = null
    try {
        console.log(`Calling: /artists/${artistName.value}`)  // ✅ ADD
        const response = await api.get(`/artists/${artistName.value}`)
        console.log("Response:", response)  // ✅ ADD
        artist.value = response.data
        scores.value = response.data.weeks || [] //falls back to an empty list
        console.log("Artist set:", artist.value)  // ✅ ADD
        console.log("Scores set:", scores.value)  // ✅ ADD
    } catch (err) {
        console.error("FULL ERROR:", err)  // ✅ CHANGED: Show full error
        console.error("Error response:", err.response)  // ✅ ADD
        error.value = `Artist "${artistName.value}" not found`
        artist.value = null 
        scores.value = [] 
        console.error(err)
    } finally {
        loading.value = false
    }
}
</script>