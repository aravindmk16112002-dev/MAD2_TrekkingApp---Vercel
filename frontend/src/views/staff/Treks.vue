<template>
  <DashboardLayout>
    <div>
      <h4 class="fw-bold mb-1">My Assigned Treks</h4>
      <p class="text-muted mb-4">Manage your assigned trekking routes</p>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border spinner-tma"></div>
      </div>
      <div v-else-if="treks.length === 0" class="text-center py-5 text-muted">
        <i class="bi bi-map display-3"></i>
        <p class="mt-3">No treks assigned to you yet.</p>
      </div>
      <div v-else class="row g-4">
        <div v-for="t in treks" :key="t.id" class="col-md-6 col-lg-4">
          <div class="card trek-card h-100">
            <div class="card-header d-flex justify-content-between align-items-start">
              <div>
                <h6 class="mb-0 fw-bold">{{ t.name }}</h6>
                <small class="opacity-75"><i class="bi bi-geo-alt me-1"></i>{{ t.location }}</small>
              </div>
              <span :class="`badge badge-${t.status.toLowerCase()}`">{{ t.status }}</span>
            </div>
            <div class="card-body d-flex flex-column">
              <div class="row g-2 mb-3 text-muted small">
                <div class="col-6">
                  <i class="bi bi-calendar3 me-1"></i>{{ t.duration }} days
                </div>
                <div class="col-6">
                  <i class="bi bi-people me-1"></i>{{ t.registered_users }} registered
                </div>
                <div class="col-6">
                  <i class="bi bi-grid me-1"></i>{{ t.available_slots }}/{{ t.total_slots }} slots
                </div>
                <div class="col-6">
                  <span :class="`badge badge-${t.difficulty.toLowerCase()}`">{{ t.difficulty }}</span>
                </div>
              </div>
              <div class="d-flex gap-2 mt-auto">
                <router-link :to="`/staff/treks/${t.id}/participants`"
                  class="btn btn-sm btn-outline-primary flex-grow-1">
                  <i class="bi bi-people me-1"></i>Participants
                </router-link>
                <button class="btn btn-sm btn-tma" @click="openUpdate(t)">
                  <i class="bi bi-pencil"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Update Modal -->
    <div class="modal fade" id="updateModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content rounded-4">
          <div class="modal-header border-0">
            <h5 class="modal-title fw-bold">Update Trek</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body px-4">
            <div v-if="updateError" class="alert alert-danger py-2">{{ updateError }}</div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Available Slots</label>
              <input v-model.number="updateForm.available_slots" type="number"
                class="form-control" min="0" :max="updateTrek?.total_slots" />
              <div class="form-text">Max: {{ updateTrek?.total_slots }}</div>
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Status</label>
              <select v-model="updateForm.status" class="form-select">
                <option>Open</option><option>Closed</option><option>Completed</option>
              </select>
            </div>
            <div class="d-flex justify-content-end gap-2">
              <button class="btn btn-outline-secondary" data-bs-dismiss="modal">Cancel</button>
              <button class="btn btn-tma" @click="saveUpdate" :disabled="saving">
                <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>Save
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
const loading = ref(true)
const saving = ref(false)
const updateTrek = ref(null)
const updateForm = ref({ available_slots: 0, status: 'Open' })
const updateError = ref('')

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
    fetchTreks()
  } catch (e) {
    updateError.value = e.response?.data?.error || 'Update failed'
  } finally {
    saving.value = false
  }
}

async function fetchTreks() {
  loading.value = true
  try {
    const res = await api.get('/staff/treks')
    treks.value = res.data.treks
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

onMounted(fetchTreks)
</script>
