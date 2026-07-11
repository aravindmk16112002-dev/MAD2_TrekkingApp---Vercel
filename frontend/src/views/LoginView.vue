<template>
  <div class="min-vh-100 d-flex align-items-center"
    style="background: linear-gradient(135deg, #1b4332 0%, #2d6a4f 100%)">
    <div class="container">
      <div class="row justify-content-center">
        <div class="col-md-5 col-lg-4">
          <div class="text-center mb-4">
            <i class="bi bi-mountain display-3 text-warning"></i>
            <h2 class="text-white fw-bold mt-2">V2Adventure</h2>
            <p class="text-white-50">Sign in to your account</p>
          </div>
          <div class="card border-0 shadow-lg rounded-4">
            <div class="card-body p-4">
              <div v-if="error" class="alert alert-danger d-flex align-items-center gap-2 py-2">
                <i class="bi bi-exclamation-circle"></i>{{ error }}
              </div>
              <form @submit.prevent="handleLogin" novalidate>
                <div class="mb-3">
                  <label class="form-label fw-semibold">Email</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-envelope"></i></span>
                    <input v-model="form.email" type="email" class="form-control"
                      placeholder="you@tma.com" required :disabled="loading" />
                  </div>
                </div>
                <div class="mb-4">
                  <label class="form-label fw-semibold">Password</label>
                  <div class="input-group">
                    <span class="input-group-text"><i class="bi bi-lock"></i></span>
                    <input v-model="form.password" :type="showPwd ? 'text' : 'password'"
                      class="form-control" required :disabled="loading" />
                    <button type="button" class="btn btn-outline-secondary"
                      @click="showPwd = !showPwd">
                      <i :class="`bi bi-eye${showPwd ? '-slash' : ''}`"></i>
                    </button>
                  </div>
                </div>
                <button type="submit" class="btn btn-tma w-100 py-2 fw-semibold"
                  :disabled="loading">
                  <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                  {{ loading ? 'Signing in...' : 'Sign In' }}
                </button>
              </form>
              <hr class="my-3">
              <p class="text-center text-muted small mb-0">
                New trekker?
                <router-link to="/register" class="fw-semibold text-decoration-none"
                  style="color:var(--tma-primary)">Create account</router-link>
              </p>
            </div>
          </div>
          <p class="text-center text-white-50 small mt-3">
            Admin & Staff: use credentials provided by admin
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const form = ref({ email: '', password: '' })
const loading = ref(false)
const error = ref('')
const showPwd = ref(false)

async function handleLogin() {
  error.value = ''
  if (!form.value.email || !form.value.password) {
    error.value = 'Please fill in all fields'
    return
  }
  loading.value = true
  const result = await auth.login(form.value.email, form.value.password)
  loading.value = false
  if (result.success) {
    const redirect = route.query.redirect
    if (redirect) return router.push(redirect)
    if (result.role === 'admin') return router.push('/admin')
    if (result.role === 'staff') return router.push('/staff')
    router.push('/dashboard')
  } else {
    error.value = result.error
  }
}
</script>
