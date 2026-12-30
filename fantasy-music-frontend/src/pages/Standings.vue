<template>
    <div class="container mx-auto p-4">
        <h1 class="text-2xl font-bold mb-4">Standings</h1>
        <div v-if="loading">Loading...</div>
        <div v-if="error" class="text-red-500">{{ error }}</div>
        <table style="width: 450px; margin: 0 auto; table-layout: fixed; border-collapse: collapse;" v-if="standings.length" class="w-full border">
            <thead class="bg-gray-100">
            <tr>
                <th class="border p-2">Team</th>
                <th class="border p-2">Wins</th>
                <th class="border p-2">Losses</th>
                <th class="border p-2">Ties</th>
            </tr>
        </thead>
            <tbody>
                <tr v-for="team in standings" :key="team.team_id" class="border">
                    <td class="border p-2">{{ team.team_name }}</td>
                    <td class="border p-2">{{ team.wins }}</td>
                    <td class="border p-2">{{ team.losses }}</td>
                    <td class="border p-2">{{ team.ties }}</td>
                </tr>
            </tbody>
        </table>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const standings = ref([])
const loading = ref(true)
const error = ref(null)

onMounted(async () => {
  try {
    const response = await api.get('/standings')
    standings.value = response.data
  } catch (err) {
    error.value = 'Failed to load standings'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>