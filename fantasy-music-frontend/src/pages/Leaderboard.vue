<template>
    <div class="container mx-auto p-4">
        <h1 class="text-2xl font-bold mb-4">Leaderboard</h1>
        <div v-if="loading">Loading...</div>
        <div v-if="error" class="text-red-500">{{ error }}</div>
        <div v-else class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
          <button 
            v-for="w in weeks"
            @click="week = w; LoadLeaderboard(week, genre)"
            :class="[
              'p-3 rounded border-2 text-left',
              week === w
                ? 'border-blue-500 bg-blue-100' 
                : 'border-gray-300 hover:border-blue-300'
            ]"
          >
            <div class="font-semibold">{{ w }}</div>
          </button>
        </div>
        <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
          <button 
            v-for="g in genres"
            @click="genre = g; LoadLeaderboard(week, genre)"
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
        
        <table style="margin-left: auto; margin-right: auto;" v-if="leaderboard.length" class="w-full border">
            <thead class="bg-gray-100">
            <tr>
                <th class="border p-2">Name</th>
                <th v-if = "genre==='All'" class="border p-2">Genre</th>
                <th class="border p-2">Score</th>
            </tr>
        </thead>
            <tbody>
                <tr v-for="artist in leaderboard" :key="artist.artist_id" class="border">
                    <td class="border p-2">{{ artist.artist_name }}</td>
                    <td v-if = "genre==='All'" class="border p-2">{{ artist.genre }}</td>
                    <td class="border p-2">{{ artist.score }}</td>
                </tr>
            </tbody>
        </table>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'
const leaderboard = ref([])
const week = ref(1)
const weeks = ref([1])
const genre = ref('All')
const genres = ref(['All', 'Hot-100', 'Hip-Hop', 'Pop', 'Country', 'Latin'])
const loading = ref(false)
const error = ref(null)

const LoadLeaderboard = async () => {
  try {
        loading.value = true
        error.value = null
        leaderboard.value = []
    const response = await api.get(`/leaderboard/${genre.value}`, {
        params: {week: week.value}
    })
    leaderboard.value = response.data
  } catch (err) {
    error.value = 'Failed to load standings'
    console.error(err)
  } finally {
    loading.value = false
  }
}
</script>