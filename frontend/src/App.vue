<template>
  <div id="app">
    <AppNavbar v-if="!isDashboardRoute" />
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppNavbar from '@/components/AppNavbar.vue'

const route = useRoute()
const dashboardRoutes = ['admin-dashboard','admin-treks','admin-staff','admin-users',
  'admin-bookings','admin-reports','staff-dashboard','staff-treks','staff-participants',
  'user-dashboard','user-bookings','user-history','user-profile']

const isDashboardRoute = computed(() => dashboardRoutes.includes(route.name))
</script>
