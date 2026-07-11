import { defineStore } from 'pinia'
import api from '@/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: JSON.parse(localStorage.getItem('tma_user') || 'null'),
    token: localStorage.getItem('tma_token') || null,
    loading: false,
    error: null,
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    isAdmin: (state) => state.user?.role === 'admin',
    isStaff: (state) => state.user?.role === 'staff',
    isUser: (state) => state.user?.role === 'user',
    userRole: (state) => state.user?.role || null,
  },

  actions: {
    async login(email, password) {
      this.loading = true
      this.error = null
      try {
        const res = await api.post('/auth/login', { email, password })
        this.token = res.data.token
        this.user = res.data.user
        localStorage.setItem('tma_token', this.token)
        localStorage.setItem('tma_user', JSON.stringify(this.user))
        api.defaults.headers.common['Authorization'] = `Bearer ${this.token}`
        return { success: true, role: this.user.role }
      } catch (err) {
        this.error = err.response?.data?.error || 'Login failed'
        return { success: false, error: this.error }
      } finally {
        this.loading = false
      }
    },

    async register(data) {
      this.loading = true
      this.error = null
      try {
        const res = await api.post('/auth/register', data)
        this.token = res.data.token
        this.user = res.data.user
        localStorage.setItem('tma_token', this.token)
        localStorage.setItem('tma_user', JSON.stringify(this.user))
        api.defaults.headers.common['Authorization'] = `Bearer ${this.token}`
        return { success: true }
      } catch (err) {
        this.error = err.response?.data?.error || 'Registration failed'
        return { success: false, error: this.error }
      } finally {
        this.loading = false
      }
    },

    async fetchMe() {
      if (!this.token) return
      try {
        const res = await api.get('/auth/me')
        this.user = res.data.user
        localStorage.setItem('tma_user', JSON.stringify(this.user))
      } catch {
        this.logout()
      }
    },

    logout() {
      this.token = null
      this.user = null
      localStorage.removeItem('tma_token')
      localStorage.removeItem('tma_user')
      delete api.defaults.headers.common['Authorization']
    },

    initAuth() {
      if (this.token) {
        api.defaults.headers.common['Authorization'] = `Bearer ${this.token}`
      }
    },
  },
})
