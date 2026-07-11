<template>
  <DashboardLayout>
    <div>
      <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 class="fw-bold mb-0">Trek Management</h4>
          <p class="text-muted mb-0">Create and manage trekking routes</p>
        </div>
        <button class="btn btn-tma" @click="openModal()">
          <i class="bi bi-plus-circle me-2"></i>Add Trek
        </button>
      </div>

      <!-- Search & Filter -->
      <div class="card border-0 shadow-sm mb-4">
        <div class="card-body py-3">
          <div class="row g-2 align-items-center">
            <div class="col-md-5">
              <div class="input-group">
                <span class="input-group-text"><i class="bi bi-search"></i></span>
                <input v-model="search" type="text" class="form-control"
                  placeholder="Search treks..." @input="debouncedFetch" />
              </div>
            </div>
            <div class="col-md-3">
              <select v-model="statusFilter" class="form-select" @change="fetchTreks">
                <option value="">All Statuses</option>
                <option v-for="s in statuses" :key="s">{{ s }}</option>
              </select>
            </div>
          </div>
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
          <div v-else-if="treks.length === 0" class="text-center py-5 text-muted">
            <i class="bi bi-map display-3"></i>
            <p class="mt-3">No treks found.</p>
          </div>
          <div v-else class="table-responsive">
            <table class="table table-hover mb-0">
              <thead class="table-tma">
                <tr>
                  <th>#</th><th>Name</th><th>Location</th><th>Difficulty</th>
                  <th>Duration</th><th>Slots</th><th>Status</th><th>Staff</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="t in treks" :key="t.id">
                  <td class="text-muted small">{{ t.id }}</td>
                  <td class="fw-semibold">{{ t.name }}</td>
                  <td>{{ t.location }}</td>
                  <td>
                    <span :class="`badge badge-${t.difficulty.toLowerCase()}`">
                      {{ t.difficulty }}
                    </span>
                  </td>
                  <td>{{ t.duration }}d</td>
                  <td>{{ t.available_slots }}/{{ t.total_slots }}</td>
                  <td>
                    <span :class="`badge badge-${t.status.toLowerCase()}`">{{ t.status }}</span>
                  </td>
                  <td class="small">{{ t.assigned_staff_name || '—' }}</td>
                  <td>
                    <div class="d-flex gap-1">
                      <button class="btn btn-sm btn-outline-primary" @click="openModal(t)"
                        title="Edit"><i class="bi bi-pencil"></i></button>
                      <button class="btn btn-sm btn-outline-success" @click="openAssign(t)"
                        title="Assign Staff"><i class="bi bi-person-check"></i></button>
                      <button class="btn btn-sm btn-outline-danger" @click="deleteTrek(t.id)"
                        title="Delete"><i class="bi bi-trash"></i></button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- Trek Modal -->
    <div class="modal fade" id="trekModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content rounded-4">
          <div class="modal-header border-0">
            <h5 class="modal-title fw-bold">{{ editing ? 'Edit Trek' : 'Add New Trek' }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body px-4">
            <div v-if="formError" class="alert alert-danger py-2">{{ formError }}</div>
            <form @submit.prevent="saveTrek" novalidate>
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Trek Name *</label>
                  <input v-model="form.name" type="text" class="form-control" required />
                </div>
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Location *</label>
                  <input v-model="form.location" type="text" class="form-control" required />
                </div>
                <div class="col-md-4">
                  <label class="form-label fw-semibold">Difficulty *</label>
                  <select v-model="form.difficulty" class="form-select" required>
                    <option value="">Select</option>
                    <option>Easy</option><option>Moderate</option><option>Hard</option>
                  </select>
                </div>
                <div class="col-md-4">
                  <label class="form-label fw-semibold">Duration (days) *</label>
                  <input v-model.number="form.duration" type="number" class="form-control"
                    min="1" required />
                </div>
                <div class="col-md-4">
                  <label class="form-label fw-semibold">Total Slots *</label>
                  <input v-model.number="form.total_slots" type="number" class="form-control"
                    min="1" required />
                </div>
                <div class="col-md-4">
                  <label class="form-label fw-semibold">Price (₹)</label>
                  <input v-model.number="form.price" type="number" class="form-control" min="0" />
                </div>
                <div class="col-md-4">
                  <label class="form-label fw-semibold">Start Date</label>
                  <input v-model="form.start_date" type="date" class="form-control" />
                </div>
                <div class="col-md-4">
                  <label class="form-label fw-semibold">End Date</label>
                  <input v-model="form.end_date" type="date" class="form-control" />
                </div>
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Altitude</label>
                  <input v-model="form.altitude" type="text" class="form-control"
                    placeholder="e.g. 4500m" />
                </div>
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Status</label>
                  <select v-model="form.status" class="form-select">
                    <option v-for="s in statuses" :key="s">{{ s }}</option>
                  </select>
                </div>
                <div class="col-12">
                  <label class="form-label fw-semibold">Meeting Point</label>
                  <input v-model="form.meeting_point" type="text" class="form-control" />
                </div>
                <div class="col-12">
                  <label class="form-label fw-semibold">Description</label>
                  <textarea v-model="form.description" class="form-control" rows="3"></textarea>
                </div>
                <div class="col-12">
                  <label class="form-label fw-semibold">What to Bring</label>
                  <textarea v-model="form.what_to_bring" class="form-control" rows="2"></textarea>
                </div>
              </div>
              <div class="d-flex justify-content-end gap-2 mt-4">
                <button type="button" class="btn btn-outline-secondary"
                  data-bs-dismiss="modal">Cancel</button>
                <button type="submit" class="btn btn-tma" :disabled="saving">
                  <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>
                  {{ editing ? 'Update' : 'Create' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

    <!-- Assign Staff Modal -->
    <div class="modal fade" id="assignModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content rounded-4">
          <div class="modal-header border-0">
            <h5 class="modal-title fw-bold">Assign Staff to Trek</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body px-4">
            <p class="text-muted">Trek: <strong>{{ assignTrek?.name }}</strong></p>
            <label class="form-label fw-semibold">Select Staff</label>
            <select v-model="selectedStaff" class="form-select">
              <option value="">— Select Staff —</option>
              <option v-for="s in staffList" :key="s.id" :value="s.staff_profile?.id">
                {{ s.name }} ({{ s.email }})
              </option>
            </select>
            <div class="d-flex justify-content-end gap-2 mt-4">
              <button class="btn btn-outline-secondary" data-bs-dismiss="modal">Cancel</button>
              <button class="btn btn-tma" @click="assignStaff" :disabled="!selectedStaff || saving">
                <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>
                Assign
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </DashboardLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Modal } from 'bootstrap'
import DashboardLayout from '@/components/DashboardLayout.vue'
import api from '@/api'

const treks = ref([])
const staffList = ref([])
const loading = ref(true)
const saving = ref(false)
const toast = ref('')
const formError = ref('')
const search = ref('')
const statusFilter = ref('')
const editing = ref(null)
const assignTrek = ref(null)
const selectedStaff = ref('')
const statuses = ['Pending', 'Approved', 'Open', 'Closed', 'Completed']

const emptyForm = () => ({
  name: '', location: '', description: '', difficulty: '', duration: 1,
  total_slots: 20, price: 0, altitude: '', meeting_point: '', what_to_bring: '',
  status: 'Pending', start_date: '', end_date: '',
})
const form = ref(emptyForm())

let debounceTimer = null
function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchTreks, 400)
}

async function fetchTreks() {
  loading.value = true
  try {
    const params = {}
    if (search.value) params.search = search.value
    if (statusFilter.value) params.status = statusFilter.value
    const res = await api.get('/admin/treks', { params })
    treks.value = res.data.treks
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

async function fetchStaff() {
  try {
    const res = await api.get('/admin/staff')
    staffList.value = res.data.staff
  } catch {}
}

function openModal(trek = null) {
  formError.value = ''
  if (trek) {
    editing.value = trek.id
    form.value = { ...trek, start_date: trek.start_date || '', end_date: trek.end_date || '' }
  } else {
    editing.value = null
    form.value = emptyForm()
  }
  new Modal(document.getElementById('trekModal')).show()
}

function openAssign(trek) {
  assignTrek.value = trek
  selectedStaff.value = trek.assigned_staff_id || ''
  new Modal(document.getElementById('assignModal')).show()
}

async function saveTrek() {
  formError.value = ''
  if (!form.value.name || !form.value.location || !form.value.difficulty || !form.value.duration) {
    formError.value = 'Please fill all required fields'
    return
  }
  saving.value = true
  try {
    if (editing.value) {
      await api.put(`/admin/treks/${editing.value}`, form.value)
      toast.value = 'Trek updated successfully'
    } else {
      await api.post('/admin/treks', form.value)
      toast.value = 'Trek created successfully'
    }
    Modal.getInstance(document.getElementById('trekModal'))?.hide()
    fetchTreks()
  } catch (e) {
    formError.value = e.response?.data?.error || 'Save failed'
  } finally {
    saving.value = false
  }
}

async function deleteTrek(id) {
  if (!confirm('Delete this trek? This cannot be undone.')) return
  try {
    await api.delete(`/admin/treks/${id}`)
    toast.value = 'Trek deleted'
    fetchTreks()
  } catch (e) {
    alert(e.response?.data?.error || 'Delete failed')
  }
}

async function assignStaff() {
  saving.value = true
  try {
    await api.post(`/admin/treks/${assignTrek.value.id}/assign-staff`,
      { staff_id: selectedStaff.value })
    toast.value = 'Staff assigned successfully'
    Modal.getInstance(document.getElementById('assignModal'))?.hide()
    fetchTreks()
  } catch (e) {
    alert(e.response?.data?.error || 'Assignment failed')
  } finally {
    saving.value = false
  }
}

onMounted(() => { fetchTreks(); fetchStaff() })
</script>
