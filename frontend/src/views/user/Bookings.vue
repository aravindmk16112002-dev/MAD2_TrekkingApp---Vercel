<template>
  <DashboardLayout>
    <div>
      <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 class="fw-bold mb-0">My Bookings</h4>
          <p class="text-muted mb-0">Manage your trek bookings</p>
        </div>
        <div class="d-flex gap-2">
          <button class="btn btn-outline-success btn-sm" @click="exportCSV">
            <i class="bi bi-download me-1"></i>Export CSV
          </button>
          <router-link to="/" class="btn btn-tma btn-sm">
            <i class="bi bi-plus me-1"></i>Book Trek
          </router-link>
        </div>
      </div>

      <!-- Filter -->
      <div class="mb-3">
        <div class="btn-group">
          <button v-for="s in statuses" :key="s"
            :class="`btn btn-sm ${filter === s ? 'btn-tma' : 'btn-outline-secondary'}`"
            @click="filter = s; fetchBookings()">{{ s }}</button>
        </div>
      </div>

      <div v-if="toast" class="alert alert-success alert-dismissible py-2">
        {{ toast }}<button type="button" class="btn-close" @click="toast=''"></button>
      </div>

      <div class="card border-0 shadow-sm rounded-4">
        <div class="card-body p-0">
          <div v-if="loading" class="text-center py-5">
            <div class="spinner-border spinner-tma"></div>
          </div>
          <div v-else-if="bookings.length === 0" class="text-center py-5 text-muted">
            <i class="bi bi-journal-x display-3"></i>
            <p class="mt-3">No bookings found.</p>
          </div>
          <div v-else class="table-responsive">
            <table class="table table-hover mb-0">
              <thead class="table-tma">
                <tr>
                  <th>#</th><th>Trek</th><th>Location</th><th>Dates</th>
                  <th>Participants</th><th>Amount</th><th>Status</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="b in bookings" :key="b.id">
                  <td class="text-muted small">{{ b.id }}</td>
                  <td class="fw-semibold">{{ b.trek_name }}</td>
                  <td>{{ b.trek_location }}</td>
                  <td class="small">
                    {{ formatDate(b.trek_start_date) }}
                    <span v-if="b.trek_end_date"> – {{ formatDate(b.trek_end_date) }}</span>
                  </td>
                  <td>{{ b.participants }}</td>
                  <td>₹{{ b.payment_amount?.toLocaleString() || 0 }}</td>
                  <td>
                    <span :class="`badge badge-${b.status.toLowerCase()}`">{{ b.status }}</span>
                  </td>
                  <td>
                    <button v-if="b.status === 'Booked'"
                      class="btn btn-sm btn-outline-danger"
                      @click="cancelBooking(b.id)" :disabled="cancelling === b.id">
                      <span v-if="cancelling === b.id"
                        class="spinner-border spinner-border-sm"></span>
                      <span v-else><i class="bi bi-x-circle"></i></span>
                    </button>
                    <span v-else class="text-muted small">—</span>
                  </td>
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
import { ref, onMounted } from 'vue'
import DashboardLayout from '@/components/DashboardLayout.vue'
import api from '@/api'

const bookings = ref([])
const loading = ref(true)
const cancelling = ref(null)
const filter = ref('All')
const toast = ref('')
const statuses = ['All', 'Booked', 'Cancelled', 'Completed']

function formatDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

async function fetchBookings() {
  loading.value = true
  try {
    const params = filter.value !== 'All' ? { status: filter.value } : {}
    const res = await api.get('/user/bookings', { params })
    bookings.value = res.data.bookings
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

async function cancelBooking(id) {
  if (!confirm('Cancel this booking?')) return
  cancelling.value = id
  try {
    await api.post(`/user/bookings/${id}/cancel`)
    toast.value = 'Booking cancelled successfully'
    fetchBookings()
  } catch (e) {
    alert(e.response?.data?.error || 'Failed to cancel')
  } finally {
    cancelling.value = null
  }
}

async function exportCSV() {
  try {
    const res = await api.get('/user/bookings/export', { responseType: 'blob' })
    const url = URL.createObjectURL(res.data)
    const a = document.createElement('a')
    a.href = url
    a.download = 'booking_history.csv'
    a.click()
    URL.revokeObjectURL(url)
  } catch {
    // Try async export
    try {
      await api.post('/user/bookings/export-async')
      toast.value = 'Export started! You will receive an email when ready.'
    } catch (e) {
      alert('Export failed')
    }
  }
}

onMounted(fetchBookings)
</script>
