import axios from 'axios'

const api = axios.create({
  baseURL: 'https://mad2-trekkingapp-vercel.onrender.com/api',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

// Attach token on every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('tma_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 globally — but only redirect if not already on a public page
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const publicPaths = ['/', '/login', '/register']
      const currentPath = window.location.pathname
      // Only redirect if on a protected route, not on public pages
      if (!publicPaths.some(p => currentPath === p) && !currentPath.startsWith('/treks')) {
        localStorage.removeItem('tma_token')
        localStorage.removeItem('tma_user')
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export default api
