<template>
  <DashboardLayout>
    <div>
      <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 class="fw-bold mb-0">Staff Management</h4>
          <p class="text-muted mb-0">Add and manage trek staff</p>
        </div>
        <button class="btn btn-tma" @click="openModal()">
          <i class="bi bi-person-plus me-2"></i>Add Staff
        </button>
      </div>

      <div class="mb-3">
        <div class="input-group" style="max-width:360px">
          <span class="input-group-text"><i class="bi bi-search"></i></span>
          <input v-model="search" type="text" class="form-control"
            placeholder="Search staff..." @input="debouncedFetch" />
        </div>
      </div>

      <div v-if="toast" class="alert alert-success alert-dismissible py-2">
        {{ toast }}<button type="button" class="btn-close" @click="toast=''"></button>
      </div>

      <div class="row g-3">
        <div v-if="loading" class="col-12 text-center py-5">
          <div class="spinner-border spinner-tma"></div>
        </div>
        <div v-else-if="staff.length === 0" class="col-12 text-center py-5 text-muted">
          <i class="bi bi-people display-3"></i>
          <p class="mt-3">No staff found.</p>
        </div>
        <div v-else v-for="s in staff" :key="s.id" class="col-md-6 col-lg-4">
          <div class="card border-0 shadow-sm rounded-4 h-100">
            <div class="card-body">
              <div class="d-flex align-items-start gap-3 mb-3">
                <div class="rounded-circle bg-primary text-white d-flex align-items-center
                  justify-content-center fw-bold flex-shrink-0"
                  style="width:48px;height:48px;font-size:1.1rem">
                  {{ initials(s.name) }}
                </div>
                <div class="flex-grow-1 overflow-hidden">
                  <div class="fw-bold text-truncate">{{ s.name }}</div>
                  <div class="text-muted small text-truncate">{{ s.email }}</div>
                  <div class="d-flex gap-1 mt-1">
                    <span :class="`badge ${s.is_active ? 'bg-success' : 'bg-secondary'}`">
                      {{ s.is_active ? 'Active' : 'Inactive' }}
                    </span>
                    <span v-if="s.is_blacklisted" class="badge bg-danger">Blacklisted</span>
                  </div>
                </div>
              </div>
              <div class="text-muted small mb-3">
                <div v-if="s.staff_profile?.expertise">
                  <i class="bi bi-star me-1"></i>{{ s.staff_profile.expertise }}
                </div>
                <div v-if="s.staff_profile?.years_experience">
                  <i class="bi bi-clock me-1"></i>{{ s.staff_profile.years_experience }} yrs exp
                </div>
                <div v-if="s.phone">
                  <i class="bi bi-telephone me-1"></i>{{ s.phone }}
                </div>
              </div>
              <div class="d-flex gap-2">
                <button class="btn btn-sm btn-outline-primary flex-grow-1"
                  @click="openModal(s)">
                  <i class="bi bi-pencil me-1"></i>Edit
                </button>
                <button class="btn btn-sm"
                  :class="s.is_active ? 'btn-outline-warning' : 'btn-outline-success'"
                  @click="toggleActive(s.id)" :title="s.is_active ? 'Deactivate' : 'Activate'">
                  <i :class="`bi bi-${s.is_active ? 'pause' : 'play'}-circle`"></i>
                </button>
                <button class="btn btn-sm"
                  :class="s.is_blacklisted ? 'btn-outline-success' : 'btn-outline-danger'"
                  @click="toggleBlacklist(s.id)"
                  :title="s.is_blacklisted ? 'Remove Blacklist' : 'Blacklist'">
                  <i :class="`bi bi-${s.is_blacklisted ? 'check' : 'slash'}-circle`"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Staff Modal -->
    <div class="modal fade" id="staffModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content rounded-4">
          <div class="modal-header border-0">
            <h5 class="modal-title fw-bold">{{ editing ? 'Edit Staff' : 'Add Staff' }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body px-4">
            <div v-if="formError" class="alert alert-danger py-2">{{ formError }}</div>
            <form @submit.prevent="saveStaff" novalidate>
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Name *</label>
                  <input v-model="form.name" type="text" class="form-control" required />
                </div>
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Email *</label>
                  <input v-model="form.email" type="email" class="form-control"
                    required :disabled="!!editing" />
                </div>
                <div class="col-md-6">
                  <label class="form-label fw-semibold">
                    Password {{ editing ? '(leave blank to keep)' : '*' }}
                  </label>
                  <input v-model="form.password" type="password" class="form-control"
                    :required="!editing" minlength="6" />
                </div>
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Phone</label>
                  <input v-model="form.phone" type="tel" class="form-control" />
                </div>
                <div class="col-12">
                  <label class="form-label fw-semibold">Expertise</label>
                  <input v-model="form.expertise" type="text" class="form-control"
                    placeholder="e.g. High Altitude, Rock Climbing" />
                </div>
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Years Experience</label>
                  <input v-model.number="form.years_experience" type="number"
                    class="form-control" min="0" />
                </div>
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Certifications</label>
                  <input v-model="form.certifications" type="text" class="form-control" />
                </div>
                <div class="col-12">
                  <label class="form-label fw-semibold">Bio</label>
                  <textarea v-model="form.bio" class="form-control" rows="2"></textarea>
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
  </DashboardLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Modal } from 'bootstrap'
import DashboardLayout from '@/components/DashboardLayout.vue'
import api from '@/api'

const staff = ref([])
const loading = ref(true)
const saving = ref(false)
const toast = ref('')
const formError = ref('')
const search = ref('')
const editing = ref(null)

const emptyForm = () => ({
  name: '', email: '', password: '', phone: '',
  bio: '', expertise: '', certifications: '', years_experience: 0,
})
const form = ref(emptyForm())

function initials(name) {
  return (name || '').split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
}

let debounceTimer = null
function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchStaff, 400)
}

async function fetchStaff() {
  loading.value = true
  try {
    const params = search.value ? { search: search.value } : {}
    const res = await api.get('/admin/staff', { params })
    staff.value = res.data.staff
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

function openModal(s = null) {
  formError.value = ''
  if (s) {
    editing.value = s.staff_profile?.id
    form.value = {
      name: s.name, email: s.email, phone: s.phone || '', password: '',
      bio: s.staff_profile?.bio || '', expertise: s.staff_profile?.expertise || '',
      certifications: s.staff_profile?.certifications || '',
      years_experience: s.staff_profile?.years_experience || 0,
    }
  } else {
    editing.value = null
    form.value = emptyForm()
  }
  new Modal(document.getElementById('staffModal')).show()
}

async function saveStaff() {
  formError.value = ''
  if (!form.value.name || !form.value.email) {
    formError.value = 'Name and email are required'; return
  }
  if (!editing.value && !form.value.password) {
    formError.value = 'Password is required'; return
  }
  saving.value = true
  try {
    if (editing.value) {
      await api.put(`/admin/staff/${editing.value}`, form.value)
      toast.value = 'Staff updated'
    } else {
      await api.post('/admin/staff', form.value)
      toast.value = 'Staff created'
    }
    Modal.getInstance(document.getElementById('staffModal'))?.hide()
    fetchStaff()
  } catch (e) {
    formError.value = e.response?.data?.error || 'Save failed'
  } finally {
    saving.value = false
  }
}

async function toggleActive(userId) {
  try {
    await api.post(`/admin/users/${userId}/toggle-active`)
    toast.value = 'Status updated'
    fetchStaff()
  } catch (e) { alert(e.response?.data?.error || 'Failed') }
}

async function toggleBlacklist(userId) {
  try {
    await api.post(`/admin/users/${userId}/toggle-blacklist`)
    toast.value = 'Blacklist status updated'
    fetchStaff()
  } catch (e) { alert(e.response?.data?.error || 'Failed') }
}

onMounted(fetchStaff)
</script>
