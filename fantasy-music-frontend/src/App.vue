<template>
  <div>
    <nav class="bg-blue-500 text-white p-4">
      
      <button @click="currentPage = 'roster'" class="mr-4 p-2">Teams</button>
      <button @click="currentPage = 'artist search'" class="mr-4 p-2">Artist Lookup</button>
      <button @click="currentPage = 'standings'" class="mr-4 p-2">Standings</button>
      <button @click="currentPage = 'leaderboard'" class="mr-4 p-2">Leaderboard</button>
      <button @click="currentPage = 'trade'" class="mr-4 p-2">Trade</button>
      <button @click="currentPage = 'waiver'" class="mr-4 p-2">Waiver</button>
    </nav>
    
    <!-- Show the right page -->
    <Standings v-if="currentPage === 'standings'" />
    <Teams v-if="currentPage === 'roster'" /> 
    <ArtistSearch v-if="currentPage === 'artist search'" />
    <Leaderboard v-if="currentPage === 'leaderboard'" />
    <Waiver v-if="currentPage === 'waiver'" />
    <Trade v-if="currentPage === 'trade'" />
  </div>
</template>

<script setup>
    import { ref } from 'vue'
    import Standings from './pages/Standings.vue'
    import Teams from './pages/Team.vue'
    import ArtistSearch from './pages/ArtistSearch.vue'
    import Leaderboard from './pages/Leaderboard.vue'
    import Waiver from './pages/Waiver.vue'
    import Trade from './pages/Trade.vue'
    const currentPage = ref('team')
</script>