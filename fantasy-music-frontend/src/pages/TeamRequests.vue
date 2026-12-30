<template>
  <div class="container mx-auto p-4">
    <button 
      @click="$emit('back')"
      class="bg-gray-500 text-white p-2 mb-4 rounded"
    >
      ← Back to Roster
    </button>

    <h1 class="text-2xl font-bold mb-4">{{ teamName }} - Pending Trade Requests</h1>

    <div v-if="loading">Loading requests...</div>
    <div v-if="error" class="text-red-500">{{ error }}</div>

    <table v-if="requests.length" class="w-full border">
      <thead class="bg-gray-100">
        <tr>
          <th class="border p-2">From: </th>
          <th class="border p-2">Date </th>
          <th class="border p-2">Artists Offered</th>
          <th class="border p-2">Artists Wanted</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="rq in requests" :key="rq.trade_request_id" class="border">
          <td class="border p-2">{{ rq.team_1_name }}</td>
          <td class="border p-2">{{ rq.created_date}}</td>
          <td class="border p-2">
            <div v-for="artist in rq.team_1_artists" :key="artist.id">
                {{ artist.name }}
            </div>
          </td>
          <td class="border p-2">
            <div v-for="artist in rq.team_2_artists" :key="artist.id">
                {{ artist.name }}
            </div>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const props = defineProps({
  teamId: Number,
  teamName: String
})

const requests = ref([])
const loading = ref(false)
const error = ref(null)

onMounted(async () => {
  loading.value = true
  error.value = null
  
  try {
    const response = await api.get(`/teams/${props.teamId}/trade_requests`)
    requests.value = response.data.pending_trades
  } catch (err) {
    error.value = 'Failed to load requests'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>