<template>
    <div class="container mx-auto p-4">
        <h1 class="text-2xl font-bold mb-4">Waiver Wire</h1>
        <div v-if="loading">Loading...</div>
        <div v-if="error" class="text-red-500">{{ error }}</div>
        <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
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
        <table style="margin-left: auto; margin-right: auto;" v-if="waiver.length" class="w-full border">
            <thead class="bg-gray-100">
            <tr>
                <th style="max-width: 120px; word-wrap: break-word;" class="border p-2">Name</th>
                <th style="padding: 5px;" class="border p-2">Week {{week}} score</th>
                <th style="padding: 5px;" class="border p-2">Total score</th>
            </tr>
        </thead>
            <tbody>
                <tr v-for="artist in waiver" :key="artist.artist_id" class="border">
                    <td style="max-width:120px; word-wrap: break-word;" class="border p-2">{{ artist.artist_name }}</td>
                    <td style="padding: 5px;" class="border p-2">{{ artist.week_score }}</td>
                    <td style="padding: 5px;" class="border p-2">{{ artist.total_score }}</td>
                </tr>
            </tbody>
        </table>
    </div>
</template>

<script setup>
    import { ref, onMounted } from 'vue'
    import { api } from '../api'
    const waiver = ref([])
    const week = ref(1)
    const genre = ref('Hot-100')
    const genres = ref(['Hot-100', 'Hip-Hop', 'Pop', 'Country', 'Latin'])
    const loading = ref(true)
    const error = ref(null)

    const fetchWaiver = async () => {
        try {
            loading.value = true
            error.value = null
            waiver.value = []
            const response = await api.get('/waivers', {
                params: {genre: genre.value, week:week.value}
            })
            waiver.value = response.data
        } catch (err) {
            error.value = 'Failed to load waiver wire'
            console.error(err)
        } finally {
            loading.value = false
        }
    }
    onMounted( async () =>{
        fetchWaiver()
    })
</script>