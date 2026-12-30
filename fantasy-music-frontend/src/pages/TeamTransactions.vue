<template>
  <div class="container mx-auto p-4">
    <button 
      @click="$emit('back')"
      class="bg-gray-500 text-white p-2 mb-4 rounded"
    >
      ← Back to Roster
    </button>

    <h1 class="text-2xl font-bold mb-4">{{ teamName }} - Transactions</h1>

    <div v-if="loading">Loading transactions...</div>
    <div v-if="error" class="text-red-500">{{ error }}</div>
    <div v-if="!loading && !error && !transactions.length" class="text-gray-500">
      No transactions found
    </div>

    <!-- DEBUG INFO -->
    <div v-if="transactions.length" class="mb-2 text-sm text-gray-600">
      Found {{ transactions.length }} transactions
    </div>

    <table v-if="transactions.length" class="w-full border">
      <thead class="bg-gray-100">
        <tr>
          <th class="border p-2">Date</th>
          <th class="border p-2">Artist</th>
          <th class="border p-2">Type</th>
          <th class="border p-2">From</th>
          <th class="border p-2">To</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="tx in transactions" :key="tx.transaction_id" class="border">
          <td class="border p-2">{{ tx.transaction_date }}</td>
          <td class="border p-2">{{ tx.artist_name }}</td>
          <td class="border p-2">{{ tx.transaction_type }}</td>
          <td class="border p-2">{{ tx.from_team_name }}</td>
          <td class="border p-2">{{ tx.to_team_name }}</td>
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

const transactions = ref([])
const loading = ref(false)
const error = ref(null)

onMounted(async () => {
  loading.value = true
  error.value = null
  
  try {
    const response = await api.get(`/teams/${props.teamId}/transactions`)
    console.log('API Response:', response.data)  // DEBUG
    
    // Check if response is nested (might be response.data.transactions instead)
    transactions.value = Array.isArray(response.data) 
      ? response.data 
      : response.data.transactions || []
      
    console.log('Transactions:', transactions.value)  // DEBUG
  } catch (err) {
    error.value = 'Failed to load transactions'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>