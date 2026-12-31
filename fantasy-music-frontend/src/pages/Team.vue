<template>
    <div class="container mx-auto p-4">
        <!-- Loading & Error States -->
        <div v-if="loading" class="text-center py-8">
            <div class="text-lg text-gray-600">Loading roster...</div>
        </div>
        <div v-if="error" class="bg-red-100 border border-red-400 text-red-700 p-4 rounded mb-4">
            {{ error }}
        </div>
        <div v-if="!showTransactions && !showRequests">
            <h1 class="text-2xl font-bold mb-6">Team Roster</h1>
            <!-- Team Selection -->
            <div class="mb-6">
                <h2 class="text-lg font-semibold mb-3">Select Team</h2>
                <div v-if="teamsLoading" class="text-gray-500">Loading teams...</div>
                <div v-else class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
                    <button 
                        v-for="t in allTeams" 
                        :key="t.team_id"
                        @click="selectTeamAndLoad(t)"
                        :class="[
                        'p-3 rounded border-2 text-left',
                        teamId === t.team_id 
                            ? 'border-blue-500 bg-blue-100' 
                            : 'border-gray-300 hover:border-blue-300'
                        ]"
                    >
                    <div class="font-semibold">{{ t.team_name }}</div>
                    </button>
                </div>
            </div>
            <!-- Team Info -->
            <div v-if="team" class="bg-gradient-to-r from-blue-50 to-blue-100 p-6 mb-6 rounded-lg border-2 border-blue-200">
                <div class="flex justify-between items-start">
                    <div>
                        <h2 class="text-3xl font-bold">{{ team.team_name }}</h2>
                        <p class="text-lg text-gray-700 mt-2">Owner: <span class="font-semibold">{{ team.owner_name }}</span></p>
                        <p class="text-gray-600 mt-1">Record: <span class="font-semibold">{{ team.team_wins }}-{{ team.team_losses }}-{{ team.team_ties }}</span></p>
                    </div>
                    <div class="flex gap-2">
                        <button 
                            @click="showTransactions = true"
                            class="bg-orange-500 hover:bg-orange-600 text-white p-3 rounded font-semibold"
                            >  
                            Transactions
                        </button>
                        <button 
                            @click="showRequests = true"
                            class="bg-purple-500 hover:bg-purple-600 text-white p-3 rounded font-semibold"
                            >
                            Trade Requests
                        </button>
                    </div>
                </div>
            </div>
            <!-- Roster Table -->
            <div v-if="team && artists.length" class="overflow-x-auto">
                <h3 class="text-xl font-bold mb-3">Roster (Week {{weekId}})</h3>
                <table style="margin-left: auto; margin-right: auto;">
                    <thead class="bg-gray-800 text-white">
                        <tr>
                            <th style="padding:0 10px" class="border p-3 text-left">Artist</th>
                            <th class="border p-3 text-left">Genre</th>
                            <th class="border p-3 text-right">Total Score</th>
                            <th style="padding:0 10px" class="border p-3 text-right">Week {{weekId}} Score</th>
                            <th class="border p-3 text-center">Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-for="artist in artists" :key="artist.artist_id" class="hover:bg-gray-50">
                            <td style="padding:0 10px" class="border p-3">{{ artist.artist_name }}</td>
                            <td class="border p-3">{{ artist.genre }}</td>
                            <td class="border p-3 text-right font-semibold">{{ artist.total_score }}</td>
                            <td style="padding:0 10px" class="border p-3 text-right font-semibold text-green-600">{{ artist.week_score }}</td>
                            <td class="border p-3 text-center">
                                <div class="flex justify-center gap-2">
                                    <!-- Change Genre -->
                                    <div class="relative">
                                        <button
                                            @click="toggleDropdown(artist.artist_id)"
                                            class="bg-blue-500 hover:bg-blue-600 text-white rounded p-2 text-sm"
                                        >
                                            Change Genre
                                        </button>
                                        <div
                                            v-if="openDropdown === artist.artist_id"
                                            class="absolute right-0 mt-1 bg-white border rounded shadow-lg z-20 min-w-32"
                                        >
                                            <button
                                                v-for="g in genres"
                                                :key="g"
                                                @click="selectGenre(artist.artist_id, g)"
                                                class="block w-full text-left px-3 py-2 text-sm hover:bg-gray-100"
                                            >
                                                {{ g }}
                                            </button>
                                        </div>
                                    </div>
                                </div>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>
            <div v-else-if="team && !artists.length" class="text-center py-8 text-gray-500">
                No artists found for this team
            </div>
        </div>
        <!-- Subpages -->
        <TeamRequests
            v-if="showRequests"
            :teamId="teamId"
            :teamName="team?.team_name"
            @back="showRequests = false"
        />
        <TeamTransactions 
            v-else-if="showTransactions"
            :teamId="teamId" 
            :teamName="team?.team_name"
            @back="showTransactions = false" 
        />
    </div>
</template>
<script setup>
    import { ref, onMounted } from 'vue'
    import { api } from '../api'
    import TeamTransactions from './TeamTransactions.vue'
    import TeamRequests from './TeamRequests.vue'

    const teamId = ref(1)
    const weekId = ref(1)
    const team = ref(null)
    const artists = ref([])
    const loading = ref(false)
    const error = ref(null)
    const teamsLoading = ref(false)
    const showTransactions = ref(false)
    const showRequests = ref(false)
    const allTeams = ref([])

    const selectTeamAndLoad = async (t) => {
        teamId.value = t.team_id
        await fetchRoster()
    }
    const fetchRoster = async () => {
        loading.value = true
        error.value = null
        try {
            const response = await api.get(`/teams/${teamId.value}`, {
                params: {week: weekId.value}
            })
            team.value = response.data
            artists.value = response.data.artists
        } catch (err) {
            error.value = 'Failed to load roster'
            console.error(err)
        } finally {
            loading.value = false
        }
    }
    const fetchTeams = async () => {
        teamsLoading.value = true
        try {
            const response = await api.get('/teams')
            allTeams.value = response.data.teams || response.data
        } catch (err) {
            console.error('Failed to load teams:', err)
        } finally {
            teamsLoading.value = false
        }
    }
    const openDropdown = ref(null)
    const toggleDropdown = (artistId) => {
    openDropdown.value = openDropdown.value === artistId
        ? null
        : artistId
    }
    const selectGenre = async (artistId, genre) => {
        openDropdown.value = null
        await changeGenre(artistId, genre)
    }
    const genres = ['Hot-100', 'Hip-Hop', 'Pop', 'Country', 'Latin', 'Bench']
    const changeGenre = async (artist_id, new_genre) => {
        try {
            const response = await api.post(
                `/artists/${artist_id}/change_genre`, null,
                {
                    params: { new_genre: new_genre }
                }
            )
            console.log(response.data.message)
            await fetchRoster()
        } catch (err) {
            console.error('Failed to change genre:', err.response?.data?.detail || err)
        }
    }
    onMounted(fetchTeams)
</script>