<template>
  <div class="container mx-auto p-4">
    <!-- Main roster input view -->
    <div v-if="!showTransactions">
      <h1 class="text-2xl font-bold mb-4">Team Roster</h1>
      
      <div class="mb-4">
        <label class="block mb-2">Select Team:</label>
        <input 
          v-model.number="teamId" 
          type="number" 
          placeholder="Enter team ID"
          class="border p-2 w-32"
        />
        <label class="block mb-2 mt-2">Week:</label>
        <input 
          v-model.number="weekId" 
          type="number" 
          class="border p-2 w-32" />
        <button 
          @click="fetchRoster"
          class="bg-blue-500 text-white p-2 ml-2 rounded"
        >
          Load Roster
        </button>
      </div>

      <div v-if="loading">Loading...</div>
      <div v-if="error" class="text-red-500">{{ error }}</div>

      <!-- Team Info -->
      <div v-if="team" class="bg-gray-100 p-4 mb-4 rounded">
        <h2 class="text-xl font-bold">{{ team.team_name }}</h2>
        <p>Owner: {{ team.owner_name }}</p>
        <p>Record: {{ team.team_wins }}-{{ team.team_losses }}-{{ team.team_ties }}</p>
        <!-- Add button to view transactions -->
        <button 
          @click="showTransactions = true"
          class="bg-green-500 text-white p-2 mt-2 rounded"
        >
          View Transactions
        </button>
      </div>

      <!-- Roster Table -->
      <table v-if="team && artists.length" class="w-full border">
        <thead class="bg-gray-100">
          <tr>
            <th class="border p-2">Artist</th>
            <th class="border p-2">Genre</th>
            <th class="border p-2">Total Score</th>
            <th class="border p-2">Week Score</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="artist in artists" :key="artist.artist_id" class="border">
            <td class="border p-2">{{ artist.artist_name }}</td>
            <td class="border p-2">{{ artist.genre }}</td>
            <td class="border p-2">{{ artist.total_score }}</td>
            <td class="border p-2">{{ artist.week_score }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Transactions subpage -->
    <TeamTransactions 
      v-else 
      :teamId="teamId" 
      :teamName="team?.team_name"
      @back="showTransactions = false" 
    />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { api } from '../api'
import TeamTransactions from './TeamTransactions.vue'

const teamId = ref(1)
const weekId = ref(null)
const team = ref(null)
const artists = ref([])
const loading = ref(false)
const error = ref(null)
const showTransactions = ref(false)

const fetchRoster = async () => {
  loading.value = true
  error.value = null
  
  try {
    const response = await api.get(`/teams/${teamId.value}`, {
        params: {
            week: weekId.value
        }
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
</script>