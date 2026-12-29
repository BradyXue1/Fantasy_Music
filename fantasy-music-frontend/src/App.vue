<template>
  <div>
    <nav class="bg-blue-500 text-white p-4">
      <button @click="currentPage = 'standings'" class="mr-4 p-2">Standings</button>
      <button @click="currentPage = 'roster'" class="mr-4 p-2">Teams</button>
    </nav>
    
    <!-- Show the right page -->
    <Standings v-if="currentPage === 'standings'" />
    <Teams v-if="currentPage === 'roster'" />  <!-- Changed from 'teams' to 'roster' -->
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Standings from './pages/Standings.vue'
import Teams from './pages/TeamRoster.vue'

const currentPage = ref('standings')
</script>