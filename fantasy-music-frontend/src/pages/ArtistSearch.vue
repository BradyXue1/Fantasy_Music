//Page files will include a template for displaying data and a script for gathering it  
<template>
    <!-- This section will be visible by default -->
    <div class="container mx-auto p-4">
        <h1 class="text-2xl font-bold mb-6">Artist Search</h1> 
        <!-- Text Input -->
        <div class="mb-6">
            <h2 class="text-lg font-semibold mb-3">Search Artist</h2>
            <div class="mb-4">
                <label class="block mb-2">Artist Name:</label>
                <!-- Press enter to run the fetchArtist script -->
                <input 
                    v-model="artistName" 
                    type="text" 
                    placeholder="Enter Artist Name"
                    @keyup.enter="fetchArtist" 
                    class="border p-2 w-32"
                />
            </div>
        </div>
        <!-- If the loading constant is true, this will be displayed -->
        <div v-if="loading" class="text-center py-8">
            <div class="text-lg text-gray-600">Loading artist...</div>
        </div>
        <!-- If the script returns an error, it will be displayed -->
        <div v-if="error" class="bg-red-100 border border-red-400 text-red-700 p-4 rounded mb-4">
            {{ error }}
        </div>
        <!-- Displaying the artist overview info once artist and scores are populated (once a search is made) -->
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
            </div><!-- Displaying the artist's score table -->
            <div style="width: 100%; overflow-x: auto;">
                <table style="width: 120px; margin: 0 auto; table-layout: fixed; border-collapse: collapse;">
                    <tr>
                        <th style="width: 80px; padding: 12px;">Week</th>
                        <th style="width: 80px; padding: 12px;">Hot 100 Score</th>
                        <th style="width: 80px; padding: 12px;">Hip Hop Score</th>
                        <th style="width: 80px; padding: 12px;">Pop Score</th>
                        <th style="width: 80px; padding: 12px;">Country Score</th>
                        <th style="width: 80px; padding: 12px;">Latin Score</th>
                    </tr>
                    <tbody>
                        <tr v-for="score in scores" :key="score.week">
                            <td style="padding: 12px;">{{ score.week }}</td>
                            <td style="padding: 12px;">{{ score.hot_100_score || 0 }}</td>
                            <td style="padding: 12px;">{{ score.hiphop_score || 0 }}</td>
                            <td style="padding: 12px;">{{ score.pop_score || 0 }}</td>
                            <td style="padding: 12px;">{{ score.country_score || 0 }}</td>
                            <td style="padding: 12px;">{{ score.latin_score || 0 }}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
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
    //This is a function
    const fetchArtist = async() => {
        if (!artistName.value.trim()) {  
            error.value = 'Please enter an artist name'
            return
        }
        loading.value = true
        error.value = null
        try {
            //response is the fields that we get from the API call
            const response = await api.get(`/artists/${artistName.value}`)
            //these are variables that break down the response
            artist.value = response.data
            scores.value = response.data.weeks || [] //falls back to an empty list
        } catch (err) {
            error.value = `Artist "${artistName.value}" not found`
            artist.value = null 
            scores.value = [] 
            console.error(err)
        } finally {
            loading.value = false
        }
    }
</script>