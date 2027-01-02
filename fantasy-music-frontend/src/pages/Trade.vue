
<template>
    <div class="container mx-auto p-4">
        <!-- Loading & Error States -->
        <div v-if="loading" class="text-center py-8">
            <div class="text-lg text-gray-600">Loading roster...</div>
        </div>

        <div v-if="error" class="bg-red-100 border border-red-400 text-red-700 p-4 rounded mb-4">
            {{ error }}
        </div>

        <h1 class="text-2xl font-bold mb-6">Make a Trade Request</h1>

        <!-- Your Team -->
        <div class="mb-6">
            <h2 class="text-lg font-semibold mb-3">Select YOUR Team</h2>

            <div v-if="teamsLoading" class="text-gray-500">
                Loading teams...
            </div>

            <div v-else class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
                <button
                    v-for="t in allTeams"
                    :key="t.team_id"
                    @click="
                        teamId = t.team_id,
                        teamName = t.team_name,
                        artistNames = [],
                        loadArtists(t.team_id),
                        tradeTeamId = null,
                        tradeTeamName = null
                    "
                    :style="{
                        border: teamId === t.team_id ? '2px solid yellow' : '2px solid gray',
                        backgroundColor: 'gray',
                        padding: '3px'
                    }"
                >
                    <div class="font-semibold">{{ t.team_name }}</div>
                </button>
            </div>
        </div>

        <!-- Trade Partner -->
        <div class="mb-6">
            <h2 class="text-lg font-semibold mb-3">
                Select the Team You Want to Trade With
            </h2>
            <button
                v-for="t in allTeams.filter(t => t.team_id !== teamId)"
                :key="t.team_id"
                @click="
                    tradeTeamId = t.team_id,
                    tradeTeamName = t.team_name,
                    artistNames = [],
                    tradeArtistNames = [],
                    loadTradeArtists(t.team_id)
                "
                :style="{
                    border: tradeTeamId === t.team_id ? '2px solid yellow' : '2px solid gray',
                    backgroundColor: 'gray',
                    padding: '3px'
                }"
            >
                <div class="font-semibold">{{ t.team_name }}</div>
            </button>
        </div>
        <p class="mt-4">
            Your Team: {{teamName}}
            Selected trade team: {{ tradeTeamName }}
        </p>
        <div v-if="teamId!=null && tradeTeamId!=null">
            <h2 class="text-lg font-semibold mb-3">
                Select artists you're giving
            </h2>
            <button
                v-for="a in availableArtists"
                :key="a"
                @click="toggleArtist(a)"
                :style="{
                    border: artistNames.includes(a) ? '2px solid yellow' : '2px solid gray',
                    backgroundColor: 'gray',
                    padding: '3px'
                }"
            >
                {{ a }}
            </button>
            <h2 class="text-lg font-semibold mb-3">
                Select artists you're getting
            </h2>
            <button
                v-for="a in tradeAvailableArtists"
                :key="a"
                @click="toggleTradeArtist(a)"
                :style="{
                    border: tradeArtistNames.includes(a) ? '2px solid yellow' : '2px solid gray',
                    backgroundColor: 'gray',
                    padding: '3px'
                }"
            >
                {{ a }}
            </button>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { api } from '../api'

const loading = ref(false)
const teamsLoading = ref(true)
const error = ref(null)

const allTeams = ref([])
const teamId = ref(null)
const teamName = ref(null)
const artistNames = ref([])
const availableArtists = ref([])
const tradeTeamId = ref(null)
const tradeTeamName = ref(null)
const tradeAvailableArtists = ref([])
const tradeArtistNames = ref([])

const fetchTeams = async () => {
    teamsLoading.value = true

    try {
        const response = await api.get('/teams')
        allTeams.value = response.data.teams || response.data

        if (allTeams.value.length > 0) {
            teamId.value = allTeams.value[0].team_id
        }
    } catch (err) {
        console.error('Failed to load teams:', err)
        error.value = 'Failed to load teams.'
    } finally {
        teamsLoading.value = false
    }
}

const loadArtists = async (team_id) => {
    availableArtists.value = await fetchArtists(team_id)
}

const loadTradeArtists = async (team_id) => {
    tradeAvailableArtists.value = await fetchArtists(team_id)
}

const toggleArtist = (artist) => {
    if (artistNames.value.includes(artist)) {
        artistNames.value = artistNames.value.filter(a => a !== artist)
    } else {
        artistNames.value.push(artist)
    }
}

const toggleTradeArtist = (artist) => {
    if (tradeArtistNames.value.includes(artist)) {
        tradeArtistNames.value = tradeArtistNames.value.filter(a => a !== artist)
    } else {
        tradeArtistNames.value.push(artist)
    }
}

const fetchArtists = async (team_id_temp) => {
    try {
        const response = await api.get(`/teams/${team_id_temp}`)
        return response.data.artists.map(artist => artist.artist_name)
    } catch (error) {
        console.error("Error fetching artists:", error);
        return []
    }
}

// Prevent selecting your own team as the trade partner
watch(teamId, () => {
    if (tradeTeamId.value === teamId.value) {
        tradeTeamId.value = null
    }
})

onMounted(fetchTeams)
</script>
