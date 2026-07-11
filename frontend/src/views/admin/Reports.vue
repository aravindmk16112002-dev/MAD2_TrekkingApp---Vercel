<template>
  <DashboardLayout>
    <div>
      <h4 class="fw-bold mb-1">Reports & Analytics</h4>
      <p class="text-muted mb-4">Trekking statistics and insights</p>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border spinner-tma"></div>
      </div>
      <template v-else>
        <div class="row g-4">
          <!-- Trek Status -->
          <div class="col-lg-4">
            <div class="card border-0 shadow-sm rounded-4 h-100">
              <div class="card-header bg-white border-0 pt-4 pb-0 px-4">
                <h6 class="fw-bold mb-0">
                  <i class="bi bi-pie-chart me-2 text-primary"></i>Trek Status Distribution
                </h6>
              </div>
              <div class="card-body">
                <div v-for="s in stats.trek_status" :key="s.status" class="mb-3">
                  <div class="d-flex justify-content-between mb-1">
                    <span class="small fw-semibold">{{ s.status }}</span>
                    <span class="small text-muted">{{ s.count }}</span>
                  </div>
                  <div class="progress" style="height:8px;border-radius:4px">
                    <div class="progress-bar" role="progressbar"
                      :style="`width:${(s.count/totalTreksDivisor)*100}%;background:${statusColor(s.status)}`">
                    </div>
                  </div>
                </div>
                <div v-if="!stats.trek_status?.length" class="text-muted text-center py-3">
                  No data
                </div>
              </div>
            </div>
          </div>

          <!-- Difficulty Distribution -->
          <div class="col-lg-4">
            <div class="card border-0 shadow-sm rounded-4 h-100">
              <div class="card-header bg-white border-0 pt-4 pb-0 px-4">
                <h6 class="fw-bold mb-0">
                  <i class="bi bi-bar-chart me-2 text-success"></i>Difficulty Distribution
                </h6>
              </div>
              <div class="card-body">
                <div v-for="d in stats.difficulty_distribution" :key="d.difficulty" class="mb-3">
                  <div class="d-flex justify-content-between mb-1">
                    <span class="small fw-semibold">{{ d.difficulty }}</span>
                    <span class="small text-muted">{{ d.count }}</span>
                  </div>
                  <div class="progress" style="height:8px;border-radius:4px">
                    <div class="progress-bar" role="progressbar"
                      :style="`width:${(d.count/totalTreksDivisor)*100}%;background:${diffColor(d.difficulty)}`">
                    </div>
                  </div>
                </div>
                <div v-if="!stats.difficulty_distribution?.length" class="text-muted text-center py-3">
                  No data
                </div>
              </div>
            </div>
          </div>

          <!-- Monthly Bookings -->
          <div class="col-lg-4">
            <div class="card border-0 shadow-sm rounded-4 h-100">
              <div class="card-header bg-white border-0 pt-4 pb-0 px-4">
                <h6 class="fw-bold mb-0">
                  <i class="bi bi-graph-up me-2 text-warning"></i>Monthly Bookings (6 months)
                </h6>
              </div>
              <div class="card-body">
                <div v-for="m in stats.monthly_bookings" :key="m.month" class="mb-3">
                  <div class="d-flex justify-content-between mb-1">
                    <span class="small fw-semibold">{{ m.month }}</span>
                    <span class="small text-muted">{{ m.count }}</span>
                  </div>
                  <div class="progress" style="height:8px;border-radius:4px">
                    <div class="progress-bar bg-warning" role="progressbar"
                      :style="`width:${(m.count/maxMonthly)*100}%`">
                    </div>
                  </div>
                </div>
                <div v-if="!stats.monthly_bookings?.length" class="text-muted text-center py-3">
                  No booking data yet
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Summary Table -->
        <div class="card border-0 shadow-sm rounded-4 mt-4">
          <div class="card-header bg-white border-0 pt-4 pb-0 px-4">
            <h6 class="fw-bold mb-0">
              <i class="bi bi-table me-2"></i>Summary
            </h6>
          </div>
          <div class="card-body">
            <div class="row g-3 text-center">
              <div class="col-sm-4">
                <div class="p-3 rounded-3" style="background:var(--tma-light)">
                  <div class="fw-bold fs-3" style="color:var(--tma-primary)">
                    {{ totalTreks }}
                  </div>
                  <div class="text-muted small">Total Treks</div>
                </div>
              </div>
              <div class="col-sm-4">
                <div class="p-3 rounded-3 bg-warning bg-opacity-10">
                  <div class="fw-bold fs-3 text-warning">{{ totalMonthlyBookings }}</div>
                  <div class="text-muted small">Bookings (6 months)</div>
                </div>
              </div>
              <div class="col-sm-4">
                <div class="p-3 rounded-3 bg-success bg-opacity-10">
                  <div class="fw-bold fs-3 text-success">
                    {{ stats.trek_status?.find(s => s.status === 'Completed')?.count || 0 }}
                  </div>
                  <div class="text-muted small">Completed Treks</div>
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
const stats = ref({ trek_status: [], difficulty_distribution: [], monthly_bookings: [] })

const totalTreks = computed(() =>
  (stats.value.trek_status || []).reduce((s, t) => s + t.count, 0)
)
// Used only as a safe denominator for progress bar width calculations
const totalTreksDivisor = computed(() => totalTreks.value || 1)
const maxMonthly = computed(() => {
  const m = stats.value.monthly_bookings || []
  return m.length ? Math.max(...m.map(x => x.count)) : 1
})
const totalMonthlyBookings = computed(() =>
  (stats.value.monthly_bookings || []).reduce((s, m) => s + m.count, 0)
)

function statusColor(s) {
  const map = { Open: '#52b788', Closed: '#6c757d', Pending: '#ffc107',
    Approved: '#0d6efd', Completed: '#198754' }
  return map[s] || '#aaa'
}

function diffColor(d) {
  return { Easy: '#52b788', Moderate: '#f4a261', Hard: '#e63946' }[d] || '#aaa'
}

onMounted(async () => {
  try {
    const res = await api.get('/admin/reports/stats')
    stats.value = res.data
  } catch (e) { console.error(e) }
  finally { loading.value = false }
})
</script>
