<template>
  <DashboardLayout>
    <div>
      <div class="d-flex align-items-center gap-3 mb-4">
        <router-link to="/staff/treks" class="btn btn-sm btn-outline-secondary">
          <i class="bi bi-arrow-left"></i>
        </router-link>
        <div>
          <h4 class="fw-bold mb-0">{{ trek?.name || 'Trek Participants' }}</h4>
          <p class="text-muted mb-0">
            <i class="bi bi-geo-alt me-1"></i>{{ trek?.location }}
          </p>
        </div>
      </div>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border spinner-tma"></div>
      </div>
      <template v-else>
        <!-- Trek Info -->
        <div class="row g-3 mb-4">
          <div class="col-sm-6 col-md-3" v-for="s in infoCards" :key="s.label">
            <div class="card border-0 shadow-sm rounded-3">
              <div class="card-body text-center py-3">
                <div class="fw-bold fs-4" :style="`color:${s.color}`">{{ s.value }}</div>
                <div class="text-muted small">{{ s.label }}</div>
              </div>
            </div>
          </div>
        </div>

        <!-- Participants Table -->
        <div class="card border-0 shadow-sm rounded-4">
          <div class="card-header bg-white border-0 pt-4 pb-0 px-4">
            <div class="d-flex justify-content-between align-items-center">
              <h6 class="fw-bold mb-0">Registered Participants ({{ participants.length }})</h6>
            </div>
          </div>
          <div class="card-body p-0">
            <div v-if="participants.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-people display-3"></i>
              <p class="mt-3">No participants registered yet.</p>
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover mb-0">
                <thead class="table-tma">
                  <tr>
                    <th>#</th><th>Name</th><th>Email</th><th>Booked On</th>
                    <th>Participants</th><th>Amount</th><th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="p in participants" :key="p.id">
                    <td class="text-muted small">{{ p.id }}</td>
                    <td class="fw-semibold">{{ p.user_name }}</td>
                    <td>{{ p.user_email }}</td>
                    <td class="small">{{ formatDate(p.booking_date) }}</td>
                    <td>{{ p.participants }}</td>
                    <td>₹{{ p.payment_amount?.toLocaleString() || 0 }}</td>
                    <td>
                      <span :class="`badge badge-${p.status.toLowerCase()}`">{{ p.status }}</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </template>
    </div>
  </DashboardLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import DashboardLayout from '@/components/DashboardLayout.vue'
import api from '@/api'

const route = useRoute()
const loading = ref(true)
const trek = ref(null)
const participants = ref([])

const infoCards = computed(() => [
  { label: 'Total Slots', value: trek.value?.total_slots || 0, color: '#2d6a4f' },
  { label: 'Available', value: trek.value?.available_slots || 0, color: '#1565c0' },
  { label: 'Registered', value: participants.value.filter(p => p.status === 'Booked').length,
    color: '#f57f17' },
  { label: 'Status', value: trek.value?.status || '—', color: '#c62828' },
])

function formatDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

onMounted(async () => {
  try {
    const res = await api.get(`/staff/treks/${route.params.id}/participants`)
    trek.value = res.data.trek
    participants.value = res.data.participants
  } catch (e) { console.error(e) }
  finally { loading.value = false }
})
</script>
