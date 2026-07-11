<template>
  <div class="min-vh-100 d-flex align-items-center py-5"
    style="background: linear-gradient(135deg, #1b4332 0%, #2d6a4f 100%)">
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-md-6 col-lg-5">
          <div class="text-center mb-4">
            <i class="bi bi-mountain display-3 text-warning"></i>
            <h2 class="text-white fw-bold mt-2">Join V2Adventure</h2>
            <p class="text-white-50">Create your trekker account</p>
          </div>
          <div class="card border-0 shadow-lg rounded-4">
            <div class="card-body p-4">
              <div v-if="error" class="alert alert-danger d-flex align-items-center gap-2 py-2">
                <i class="bi bi-exclamation-circle"></i>{{ error }}
              </div>
              <div v-if="success" class="alert alert-success d-flex align-items-center gap-2 py-2">
                <i class="bi bi-check-circle"></i>{{ success }}
              </div>
              <form @submit.prevent="handleRegister" novalidate>
                <div class="row g-3">
                  <div class="col-12">
                    <label class="form-label fw-semibold">Full Name *</label>
                    <input v-model="form.name" type="text" class="form-control"
                      placeholder="John Doe" required minlength="2" :disabled="loading" />
                  </div>
                  <div class="col-12">
                    <label class="form-label fw-semibold">Email *</label>
                    <input v-model="form.email" type="email" class="form-control"
                      placeholder="you@example.com" required :disabled="loading" />
                  </div>
                  <div class="col-md-6">
                    <label class="form-label fw-semibold">Password *</label>
                    <div class="input-group">
                      <input v-model="form.password" :type="showPwd ? 'text' : 'password'"
                        class="form-control" placeholder="Min 6 chars" required
                        minlength="6" :disabled="loading" />
                      <button type="button" class="btn btn-outline-secondary"
                        @click="showPwd = !showPwd">
                        <i :class="`bi bi-eye${showPwd ? '-slash' : ''}`"></i>
                      </button>
                    </div>
                  </div>
                  <div class="col-md-6">
                    <label class="form-label fw-semibold">Phone</label>
                    <input v-model="form.phone" type="tel" class="form-control"
                      placeholder="+91 9876543210" :disabled="loading" />
                  </div>
                  <div class="col-12">
                    <label class="form-label fw-semibold">Emergency Contact</label>
                    <input v-model="form.emergency_contact" type="text" class="form-control"
                      placeholder="Name & phone of emergency contact" :disabled="loading" />
                  </div>
                </div>
                <button type="submit" class="btn btn-tma w-100 py-2 fw-semibold mt-4"
                  :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  {{ loading ? 'Creating account...' : 'Create Account' }}
                </button>
              </form>
              <hr class="my-3">
              <p class="text-center text-muted small mb-0">
                Already have an account?
                <router-link to="/login" class="fw-semibold text-decoration-none"
                  style="color:var(--tma-primary)">Sign in</router-link>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const form = ref({ name: '', email: '', password: '', phone: '', emergency_contact: '' })
const loading = ref(false)
const error = ref('')
const success = ref('')
const showPwd = ref(false)

async function handleRegister() {
  error.value = ''
  if (!form.value.name || !form.value.email || !form.value.password) {
    error.value = 'Name, email, and password are required'
    return
  }
  if (form.value.password.length < 6) {
    error.value = 'Password must be at least 6 characters'
    return
  }
  loading.value = true
  const result = await auth.register(form.value)
  loading.value = false
  if (result.success) {
    success.value = 'Account created! Redirecting...'
    setTimeout(() => router.push('/dashboard'), 1000)
  } else {
    error.value = result.error
  }
}
</script>
