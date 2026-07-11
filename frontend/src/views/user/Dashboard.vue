<template>
  <DashboardLayout>
    <div>
      <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 class="fw-bold mb-0">Welcome back, {{ auth.user?.name }}!</h4>
          <p class="text-muted mb-0">Here's your trekking overview</p>
        </div>
        <router-link to="/" class="btn btn-tma">
          <i class="bi bi-search me-2"></i>Browse Treks
        </router-link>
      </div>

      <!-- Stats -->
      <div class="row g-3 mb-4">
        <div class="col-sm-6 col-xl-3" v-for="s in statCards" :key="s.label">
          <div class="card stat-card border-0">
            <div class="card-body d-flex align-items-center gap-3 p-3">
              <div class="stat-icon" :style="`background:${s.bg}`">
                <i :class="`bi ${s.icon}`" :style="`color:${s.color}`"></i>
              </div>
              <div>
                <div class="fw-bold fs-4">{{ s.value }}</div>
                <div class="text-muted small">{{ s.label }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Recent Bookings -->
      <div class="card border-0 shadow-sm rounded-4">
        <div class="card-header bg-white border-0 pt-4 pb-0 px-4">
          <div class="d-flex justify-content-between align-items-center">
            <h6 class="fw-bold mb-0">Recent Bookings</h6>
            <router-link to="/my-bookings" class="btn btn-sm btn-outline-secondary">
              View All
            </router-link>
          </div>
        </div>
        <div class="card-body p-0">
          <div v-if="loading" class="text-center py-4">
            <div class="spinner-border spinner-tma spinner-border-sm"></div>
          </div>
          <div v-else-if="recentBookings.length === 0" class="text-center py-4 text-muted">
            <i class="bi bi-journal-x display-4"></i>
            <p class="mt-2">No bookings yet. <router-link to="/">Browse treks</router-link></p>
          </div>
          <div v-else class="table-responsive">
            <table class="table table-hover mb-0">
              <thead class="table-tma">
                <tr>
                  <th>Trek</th><th>Location</th><th>Start Date</th>
                  <th>Status</th><th>Payment</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="b in recentBookings" :key="b.id">
                  <td class="fw-semibold">{{ b.trek_name }}</td>
                  <td>{{ b.trek_location }}</td>
                  <td>{{ formatDate(b.trek_start_date) }}</td>
                  <td><span :class="`badge badge-${b.status.toLowerCase()}`">{{ b.status }}</span></td>
                  <td><span class="badge bg-secondary">{{ b.payment_status }}</span></td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </DashboardLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import DashboardLayout from '@/components/DashboardLayout.vue'
import { useAuthStore } from '@/stores/auth'
import api from '@/api'

const auth = useAuthStore()
const loading = ref(true)
const data = ref({})

const statCards = computed(() => [
  { label: 'Total Bookings', value: data.value.total_bookings || 0,
    icon: 'bi-journal-check', bg: '#e8f5e9', color: '#2d6a4f' },
  { label: 'Active Bookings', value: data.value.active_bookings || 0,
    icon: 'bi-calendar-check', bg: '#e3f2fd', color: '#1565c0' },
  { label: 'Completed Treks', value: data.value.completed_treks || 0,
    icon: 'bi-trophy', bg: '#fff8e1', color: '#f57f17' },
  { label: 'Open Treks', value: data.value.open_treks || 0,
    icon: 'bi-map', bg: '#fce4ec', color: '#c62828' },
])

const recentBookings = computed(() => data.value.recent_bookings || [])

function formatDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

onMounted(async () => {
  try {
    const res = await api.get('/user/dashboard')
    data.value = res.data
  } catch (e) { console.error(e) }
  finally { loading.value = false }
})
</script>
