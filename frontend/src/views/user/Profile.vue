<template>
  <DashboardLayout>
    <div class="row justify-content-center">
      <div class="col-lg-7">
        <h4 class="fw-bold mb-1">My Profile</h4>
        <p class="text-muted mb-4">Update your personal information</p>

        <div v-if="toast" class="alert alert-success py-2">
          <i class="bi bi-check-circle me-2"></i>{{ toast }}
        </div>
        <div v-if="error" class="alert alert-danger py-2">
          <i class="bi bi-exclamation-circle me-2"></i>{{ error }}
        </div>

        <div class="card border-0 shadow-sm rounded-4">
          <div class="card-body p-4">
            <!-- Avatar -->
            <div class="text-center mb-4">
              <div class="rounded-circle bg-success text-white d-inline-flex align-items-center
                justify-content-center fw-bold mx-auto"
                style="width:80px;height:80px;font-size:2rem">
                {{ initials }}
              </div>
              <div class="mt-2 fw-semibold fs-5">{{ auth.user?.name }}</div>
              <div class="text-muted small">{{ auth.user?.email }}</div>
              <span class="badge bg-success mt-1">Trekker</span>
            </div>

            <form @submit.prevent="saveProfile" novalidate>
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Full Name *</label>
                  <input v-model="form.name" type="text" class="form-control"
                    required minlength="2" :disabled="saving" />
                </div>
                <div class="col-md-6">
                  <label class="form-label fw-semibold">Phone</label>
                  <input v-model="form.phone" type="tel" class="form-control"
                    :disabled="saving" />
                </div>
                <div class="col-12">
                  <label class="form-label fw-semibold">Emergency Contact</label>
                  <input v-model="form.emergency_contact" type="text" class="form-control"
                    placeholder="Name & phone" :disabled="saving" />
                </div>
                <div class="col-12"><hr class="my-1"></div>
                <div class="col-12">
                  <label class="form-label fw-semibold">New Password
                    <span class="text-muted fw-normal">(leave blank to keep current)</span>
                  </label>
                  <div class="input-group">
                    <input v-model="form.password" :type="showPwd ? 'text' : 'password'"
                      class="form-control" placeholder="Min 6 characters" :disabled="saving" />
                    <button type="button" class="btn btn-outline-secondary"
                      @click="showPwd = !showPwd">
                      <i :class="`bi bi-eye${showPwd ? '-slash' : ''}`"></i>
                    </button>
                  </div>
                </div>
              </div>
              <button type="submit" class="btn btn-tma w-100 py-2 fw-semibold mt-4"
                :disabled="saving">
                <span v-if="saving" class="spinner-border spinner-border-sm me-2"></span>
                {{ saving ? 'Saving...' : 'Save Changes' }}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  </DashboardLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import DashboardLayout from '@/components/DashboardLayout.vue'
import { useAuthStore } from '@/stores/auth'
import api from '@/api'

const auth = useAuthStore()
const saving = ref(false)
const toast = ref('')
const error = ref('')
const showPwd = ref(false)

const form = ref({ name: '', phone: '', emergency_contact: '', password: '' })

const initials = computed(() => {
  const name = auth.user?.name || ''
  return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
})

onMounted(() => {
  form.value.name = auth.user?.name || ''
  form.value.phone = auth.user?.phone || ''
  form.value.emergency_contact = auth.user?.emergency_contact || ''
})

async function saveProfile() {
  error.value = ''
  toast.value = ''
  if (!form.value.name.trim()) { error.value = 'Name is required'; return }
  if (form.value.password && form.value.password.length < 6) {
    error.value = 'Password must be at least 6 characters'; return
  }
  saving.value = true
  try {
    const payload = { ...form.value }
    if (!payload.password) delete payload.password
    const res = await api.put('/auth/profile', payload)
    auth.user = res.data.user
    localStorage.setItem('tma_user', JSON.stringify(auth.user))
    toast.value = 'Profile updated successfully!'
    form.value.password = ''
  } catch (e) {
    error.value = e.response?.data?.error || 'Update failed'
  } finally {
    saving.value = false
  }
}
</script>
