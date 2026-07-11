<template>
  <DashboardLayout>
    <div>
      <h4 class="fw-bold mb-1">Admin Dashboard</h4>
      <p class="text-muted mb-4">System overview and statistics</p>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border spinner-tma"></div>
      </div>
      <template v-else>
        <!-- Stat Cards -->
        <div class="row g-3 mb-4">
          <div class="col-sm-6 col-xl-3" v-for="s in statCards" :key="s.label">
            <div class="card stat-card border-0">
              <div class="card-body d-flex align-items-center gap-3 p-3">
                <div class="stat-icon" :style="`background:${s.bg}`">
                  <i :class="`bi ${s.icon}`" :style="`color:${s.color}`"></i>
                </div>
                <div>
                  <div class="fw-bold fs-3">{{ s.value }}</div>
                  <div class="text-muted small">{{ s.label }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="row g-4">
          <!-- Popular Treks -->
          <div class="col-lg-6">
            <div class="card border-0 shadow-sm rounded-4 h-100">
              <div class="card-header bg-white border-0 pt-4 pb-0 px-4">
                <h6 class="fw-bold mb-0">
                  <i class="bi bi-trophy me-2 text-warning"></i>Popular Treks
                </h6>
              </div>
              <div class="card-body">
                <div v-if="!stats.popular_treks?.length" class="text-muted text-center py-3">
                  No data yet
                </div>
                <div v-else>
                  <div v-for="(t, i) in stats.popular_treks" :key="i" class="mb-3">
                    <div class="d-flex justify-content-between mb-1">
                      <span class="fw-semibold small">{{ t.name }}</span>
                      <span class="text-muted small">{{ t.bookings }} bookings</span>
                    </div>
                    <div class="progress" style="height:6px">
                      <div class="progress-bar" role="progressbar"
                        :style="`width:${(t.bookings / maxBookings) * 100}%;background:var(--tma-primary)`">
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Trek Status Breakdown -->
          <div class="col-lg-6">
            <div class="card border-0 shadow-sm rounded-4 h-100">
              <div class="card-header bg-white border-0 pt-4 pb-0 px-4">
                <h6 class="fw-bold mb-0">
                  <i class="bi bi-pie-chart me-2 text-primary"></i>Trek Status
                </h6>
              </div>
              <div class="card-body">
                <div v-for="s in trekStatus" :key="s.status" class="mb-3">
                  <div class="d-flex justify-content-between mb-1">
                    <span class="fw-semibold small">{{ s.status }}</span>
                    <span class="text-muted small">{{ s.count }}</span>
                  </div>
                  <div class="progress" style="height:6px">
                    <div class="progress-bar" role="progressbar"
                      :style="`width:${(s.count / totalTreksDivisor) * 100}%;background:${statusColor(s.status)}`">
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Quick Actions -->
        <div class="row g-3 mt-2">
          <div class="col-12">
            <div class="card border-0 shadow-sm rounded-4">
              <div class="card-body p-4">
                <h6 class="fw-bold mb-3">Quick Actions</h6>
                <div class="d-flex flex-wrap gap-2">
                  <router-link to="/admin/treks" class="btn btn-tma">
                    <i class="bi bi-plus-circle me-2"></i>Add Trek
                  </router-link>
                  <router-link to="/admin/staff" class="btn btn-outline-primary">
                    <i class="bi bi-person-plus me-2"></i>Add Staff
                  </router-link>
                  <router-link to="/admin/bookings" class="btn btn-outline-secondary">
                    <i class="bi bi-journal-check me-2"></i>View Bookings
                  </router-link>
                  <router-link to="/admin/reports" class="btn btn-outline-success">
                    <i class="bi bi-bar-chart me-2"></i>Reports
                  </router-link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>
    </div>
  </DashboardLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import DashboardLayout from '@/components/DashboardLayout.vue'
import api from '@/api'

const loading = ref(true)
const stats = ref({})
const trekStatus = ref([])

const statCards = computed(() => [
  { label: 'Total Treks', value: stats.value.total_treks || 0,
    icon: 'bi-map', bg: '#e8f5e9', color: '#2d6a4f' },
  { label: 'Total Users', value: stats.value.total_users || 0,
    icon: 'bi-people', bg: '#e3f2fd', color: '#1565c0' },
  { label: 'Total Staff', value: stats.value.total_staff || 0,
    icon: 'bi-person-badge', bg: '#fff8e1', color: '#f57f17' },
  { label: 'Total Bookings', value: stats.value.total_bookings || 0,
    icon: 'bi-journal-check', bg: '#fce4ec', color: '#c62828' },
])

const maxBookings = computed(() => {
  const p = stats.value.popular_treks || []
  return p.length ? Math.max(...p.map(t => t.bookings)) : 1
})

const totalTreks = computed(() => {
  return trekStatus.value.reduce((s, t) => s + t.count, 0)
})
// Safe divisor for progress bar width — never divide by zero
const totalTreksDivisor = computed(() => totalTreks.value || 1)

function statusColor(s) {
  const map = { Open: '#52b788', Closed: '#6c757d', Pending: '#ffc107',
    Approved: '#0d6efd', Completed: '#198754' }
  return map[s] || '#aaa'
}

onMounted(async () => {
  try {
    const [dashRes, statsRes] = await Promise.all([
      api.get('/admin/dashboard'),
      api.get('/admin/reports/stats'),
    ])
    stats.value = dashRes.data
    trekStatus.value = statsRes.data.trek_status || []
  } catch (e) { console.error(e) }
  finally { loading.value = false }
})
</script>
