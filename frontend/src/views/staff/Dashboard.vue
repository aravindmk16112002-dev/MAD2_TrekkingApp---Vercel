<template>
  <DashboardLayout>
    <div>
      <h4 class="fw-bold mb-1">Staff Dashboard</h4>
      <p class="text-muted mb-4">Your assigned treks overview</p>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border spinner-tma"></div>
      </div>
      <template v-else>
        <!-- Stats -->
        <div class="row g-3 mb-4">
          <div class="col-sm-6 col-md-3" v-for="s in statCards" :key="s.label">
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

        <!-- Assigned Treks -->
        <div class="card border-0 shadow-sm rounded-4">
          <div class="card-header bg-white border-0 pt-4 pb-0 px-4">
            <h6 class="fw-bold mb-0">Assigned Treks</h6>
          </div>
          <div class="card-body p-0">
            <div v-if="!treks.length" class="text-center py-5 text-muted">
              <i class="bi bi-map display-3"></i>
              <p class="mt-3">No treks assigned yet.</p>
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover mb-0">
                <thead class="table-tma">
                  <tr>
                    <th>Trek</th><th>Location</th><th>Dates</th>
                    <th>Slots</th><th>Registered</th><th>Status</th><th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="t in treks" :key="t.id">
                    <td class="fw-semibold">{{ t.name }}</td>
                    <td>{{ t.location }}</td>
                    <td class="small">
                      {{ formatDate(t.start_date) }}
                      <span v-if="t.end_date"> – {{ formatDate(t.end_date) }}</span>
                    </td>
                    <td>{{ t.available_slots }}/{{ t.total_slots }}</td>
                    <td>
                      <span class="badge bg-primary">{{ t.registered_users }}</span>
                    </td>
                    <td>
                      <span :class="`badge badge-${t.status.toLowerCase()}`">{{ t.status }}</span>
                    </td>
                    <td>
                      <div class="d-flex gap-1">
                        <router-link :to="`/staff/treks/${t.id}/participants`"
                          class="btn btn-sm btn-outline-primary" title="View Participants">
                          <i class="bi bi-people"></i>
                        </router-link>
                        <button class="btn btn-sm btn-outline-success"
                          @click="openUpdate(t)" title="Update">
                          <i class="bi bi-pencil"></i>
                        </button>
                        <button v-if="t.status !== 'Completed'"
                          class="btn btn-sm btn-outline-secondary"
                          @click="markComplete(t.id)" title="Mark Complete">
                          <i class="bi bi-check-circle"></i>
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </template>
    </div>

    <!-- Update Trek Modal -->
    <div class="modal fade" id="updateModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content rounded-4">
          <div class="modal-header border-0">
            <h5 class="modal-title fw-bold">Update Trek</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body px-4">
            <p class="text-muted">Trek: <strong>{{ updateTrek?.name }}</strong></p>
            <div v-if="updateError" class="alert alert-danger py-2">{{ updateError }}</div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Available Slots</label>
              <input v-model.number="updateForm.available_slots" type="number"
                class="form-control" min="0" :max="updateTrek?.total_slots" />
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Status</label>
              <select v-model="updateForm.status" class="form-select">
                <option>Open</option>
                <option>Closed</option>
                <option>Completed</option>
              </select>
            </div>
            <div class="d-flex justify-content-end gap-2">
              <button class="btn btn-outline-secondary" data-bs-dismiss="modal">Cancel</button>
              <button class="btn btn-tma" @click="saveUpdate" :disabled="saving">
                <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>
                Save
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </DashboardLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Modal } from 'bootstrap'
import DashboardLayout from '@/components/DashboardLayout.vue'
import api from '@/api'

const loading = ref(true)
const saving = ref(false)
const treks = ref([])
const data = ref({})
const updateTrek = ref(null)
const updateForm = ref({ available_slots: 0, status: 'Open' })
const updateError = ref('')

const statCards = computed(() => [
  { label: 'Assigned Treks', value: data.value.total_assigned || 0,
    icon: 'bi-map', bg: '#e8f5e9', color: '#2d6a4f' },
  { label: 'Open Treks', value: treks.value.filter(t => t.status === 'Open').length,
    icon: 'bi-calendar-check', bg: '#e3f2fd', color: '#1565c0' },
  { label: 'Total Participants', value: treks.value.reduce((s, t) => s + t.registered_users, 0),
    icon: 'bi-people', bg: '#fff8e1', color: '#f57f17' },
  { label: 'Completed', value: treks.value.filter(t => t.status === 'Completed').length,
    icon: 'bi-trophy', bg: '#fce4ec', color: '#c62828' },
])

function formatDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

function openUpdate(trek) {
  updateTrek.value = trek
  updateForm.value = { available_slots: trek.available_slots, status: trek.status }
  updateError.value = ''
  new Modal(document.getElementById('updateModal')).show()
}

async function saveUpdate() {
  updateError.value = ''
  saving.value = true
  try {
    await api.put(`/staff/treks/${updateTrek.value.id}`, updateForm.value)
    Modal.getInstance(document.getElementById('updateModal'))?.hide()
    fetchData()
  } catch (e) {
    updateError.value = e.response?.data?.error || 'Update failed'
  } finally {
    saving.value = false
  }
}

async function markComplete(id) {
  if (!confirm('Mark this trek as completed?')) return
  try {
    await api.post(`/staff/treks/${id}/complete`)
    fetchData()
  } catch (e) {
    alert(e.response?.data?.error || 'Failed')
  }
}

async function fetchData() {
  loading.value = true
  try {
    const res = await api.get('/staff/dashboard')
    data.value = res.data
    treks.value = res.data.assigned_treks || []
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

onMounted(fetchData)
</script>
