<template>
  <DashboardLayout>
    <div>
      <h4 class="fw-bold mb-1">Trekking History</h4>
      <p class="text-muted mb-4">All your completed treks</p>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border spinner-tma"></div>
      </div>
      <div v-else-if="history.length === 0" class="text-center py-5">
        <i class="bi bi-clock-history display-3 text-muted"></i>
        <p class="mt-3 text-muted">No completed treks yet. Start your adventure!</p>
        <router-link to="/" class="btn btn-tma">Browse Treks</router-link>
      </div>
      <div v-else class="row g-3">
        <div v-for="b in history" :key="b.id" class="col-md-6 col-lg-4">
          <div class="card border-0 shadow-sm rounded-4 h-100">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-start mb-2">
                <h6 class="fw-bold mb-0">{{ b.trek_name }}</h6>
                <span class="badge bg-success">Completed</span>
              </div>
              <p class="text-muted small mb-2">
                <i class="bi bi-geo-alt me-1"></i>{{ b.trek_location }}
              </p>
              <div class="row g-1 text-muted small">
                <div class="col-6">
                  <i class="bi bi-calendar3 me-1"></i>
                  {{ formatDate(b.trek_start_date) }}
                </div>
                <div class="col-6">
                  <i class="bi bi-people me-1"></i>{{ b.participants }} person(s)
                </div>
                <div class="col-6">
                  <i class="bi bi-bar-chart me-1"></i>{{ b.trek_difficulty }}
                </div>
                <div class="col-6">
                  <i class="bi bi-currency-rupee me-1"></i>
                  ₹{{ b.payment_amount?.toLocaleString() || 0 }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </DashboardLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import DashboardLayout from '@/components/DashboardLayout.vue'
import api from '@/api'

const history = ref([])
const loading = ref(true)

function formatDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

onMounted(async () => {
  try {
    const res = await api.get('/user/history')
    history.value = res.data.history
  } catch (e) { console.error(e) }
  finally { loading.value = false }
})
</script>
