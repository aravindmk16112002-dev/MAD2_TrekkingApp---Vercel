<template>
  <DashboardLayout>
    <div>
      <h4 class="fw-bold mb-1">All Bookings</h4>
      <p class="text-muted mb-4">View and manage all trek bookings</p>

      <div class="d-flex flex-wrap gap-2 mb-3">
        <button v-for="s in statuses" :key="s"
          :class="`btn btn-sm ${filter === s ? 'btn-tma' : 'btn-outline-secondary'}`"
          @click="filter = s; fetchBookings()">{{ s }}</button>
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
                  <th>#</th><th>User</th><th>Trek</th><th>Location</th>
                  <th>Booked On</th><th>Participants</th><th>Amount</th>
                  <th>Status</th><th>Payment</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="b in bookings" :key="b.id">
                  <td class="text-muted small">{{ b.id }}</td>
                  <td>
                    <div class="fw-semibold">{{ b.user_name }}</div>
                    <div class="text-muted small">{{ b.user_email }}</div>
                  </td>
                  <td class="fw-semibold">{{ b.trek_name }}</td>
                  <td>{{ b.trek_location }}</td>
                  <td class="small">{{ formatDate(b.booking_date) }}</td>
                  <td>{{ b.participants }}</td>
                  <td>₹{{ b.payment_amount?.toLocaleString() || 0 }}</td>
                  <td>
                    <span :class="`badge badge-${b.status.toLowerCase()}`">{{ b.status }}</span>
                  </td>
                  <td>
                    <span class="badge bg-secondary">{{ b.payment_status }}</span>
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
const filter = ref('All')
const statuses = ['All', 'Booked', 'Cancelled', 'Completed']

function formatDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

async function fetchBookings() {
  loading.value = true
  try {
    const params = filter.value !== 'All' ? { status: filter.value } : {}
    const res = await api.get('/admin/bookings', { params })
    bookings.value = res.data.bookings
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

onMounted(fetchBookings)
</script>
