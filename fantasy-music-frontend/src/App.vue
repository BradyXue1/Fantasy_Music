<template>
  <div>
    <nav class="bg-blue-500 text-white p-4">
      <button @click="currentPage = 'standings'" class="mr-4 p-2">Standings</button>
      <button @click="currentPage = 'roster'" class="p-2">Team Roster</button>
    </nav>
    
    <Standings v-if="currentPage === 'standings'" />
    <TeamRoster v-if="currentPage === 'roster'" />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Standings from './pages/Standings.vue'
import TeamRoster from './pages/TeamRoster.vue'

const currentPage = ref('standings')
</script>