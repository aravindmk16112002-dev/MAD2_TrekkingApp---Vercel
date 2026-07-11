<template>
  <div>
    <!-- Hero -->
    <section class="hero-section">
      <div class="container text-center position-relative">
        <h1 class="display-4 fw-bold mb-3">
          <i class="bi bi-mountain me-2 text-warning"></i>Discover Your Next Trek
        </h1>
        <p class="lead mb-4 opacity-75">
          Explore breathtaking trails, book your adventure, and connect with fellow trekkers.
        </p>
        <div class="d-flex justify-content-center gap-3 flex-wrap">
          <a href="#treks" class="btn btn-warning btn-lg fw-semibold px-4">
            <i class="bi bi-search me-2"></i>Browse Treks
          </a>
          <router-link v-if="!auth.isLoggedIn" to="/register"
            class="btn btn-outline-light btn-lg px-4">
            Join Now
          </router-link>
        </div>
        <!-- Stats bar -->
        <div class="row justify-content-center mt-5 g-3">
          <div class="col-auto">
            <div class="bg-white bg-opacity-10 rounded-3 px-4 py-2 text-white">
              <div class="fw-bold fs-4">{{ stats.open_treks || '0' }}</div>
              <div class="small opacity-75">Open Treks</div>
            </div>
          </div>
          <div class="col-auto">
            <div class="bg-white bg-opacity-10 rounded-3 px-4 py-2 text-white">
              <div class="fw-bold fs-4">{{ stats.total_bookings || '0' }}</div>
              <div class="small opacity-75">Bookings Made</div>
            </div>
          </div>
          <div class="col-auto">
            <div class="bg-white bg-opacity-10 rounded-3 px-4 py-2 text-white">
              <div class="fw-bold fs-4">{{ stats.total_treks || '0' }}</div>
              <div class="small opacity-75">Total Routes</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Search & Filter -->
    <section id="treks" class="py-5 bg-light">
      <div class="container">
        <h2 class="fw-bold mb-4 text-center">
          <i class="bi bi-compass me-2" style="color:var(--tma-primary)"></i>Available Treks
        </h2>

        <!-- Filters -->
        <div class="card border-0 shadow-sm mb-4">
          <div class="card-body">
            <div class="row g-3 align-items-end">
              <div class="col-md-4">
                <label class="form-label fw-semibold small">Search</label>
                <div class="input-group">
                  <span class="input-group-text"><i class="bi bi-search"></i></span>
                  <input v-model="filters.search" type="text" class="form-control"
                    placeholder="Trek name or location..." @input="debouncedFetch" />
                </div>
              </div>
              <div class="col-md-2">
                <label class="form-label fw-semibold small">Difficulty</label>
                <select v-model="filters.difficulty" class="form-select" @change="fetchTreks">
                  <option value="">All</option>
                  <option>Easy</option>
                  <option>Moderate</option>
                  <option>Hard</option>
                </select>
              </div>
              <div class="col-md-2">
                <label class="form-label fw-semibold small">Duration (days)</label>
                <input v-model="filters.duration" type="number" class="form-control"
                  placeholder="Any" min="1" @change="fetchTreks" />
              </div>
              <div class="col-md-2">
                <label class="form-label fw-semibold small">Location</label>
                <input v-model="filters.location" type="text" class="form-control"
                  placeholder="Any" @input="debouncedFetch" />
              </div>
              <div class="col-md-2">
                <button class="btn btn-outline-secondary w-100" @click="clearFilters">
                  <i class="bi bi-x-circle me-1"></i>Clear
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Trek Grid -->
        <div v-if="loading" class="text-center py-5">
          <div class="spinner-border spinner-tma" role="status"></div>
          <p class="mt-2 text-muted">Loading treks...</p>
        </div>

        <div v-else-if="treks.length === 0" class="text-center py-5">
          <i class="bi bi-map display-1 text-muted"></i>
          <p class="mt-3 text-muted fs-5">No treks found. Try different filters.</p>
        </div>

        <div v-else class="row g-4">
          <div v-for="trek in treks" :key="trek.id" class="col-md-6 col-lg-4">
            <TrekCard :trek="trek" />
          </div>
        </div>

        <!-- Pagination -->
        <div v-if="totalPages > 1" class="d-flex justify-content-center mt-4">
          <nav>
            <ul class="pagination">
              <li class="page-item" :class="{ disabled: page === 1 }">
                <button class="page-link" @click="changePage(page - 1)">
                  <i class="bi bi-chevron-left"></i>
                </button>
              </li>
              <li v-for="p in totalPages" :key="p" class="page-item"
                :class="{ active: p === page }">
                <button class="page-link" @click="changePage(p)">{{ p }}</button>
              </li>
              <li class="page-item" :class="{ disabled: page === totalPages }">
                <button class="page-link" @click="changePage(page + 1)">
                  <i class="bi bi-chevron-right"></i>
                </button>
              </li>
            </ul>
          </nav>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'
import TrekCard from '@/components/TrekCard.vue'

const auth = useAuthStore()
const treks = ref([])
const loading = ref(false)
const page = ref(1)
const totalPages = ref(1)
const stats = ref({})

const filters = ref({ search: '', difficulty: '', duration: '', location: '' })

let debounceTimer = null
function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => { page.value = 1; fetchTreks() }, 400)
}

async function fetchTreks() {
  loading.value = true
  try {
    const params = { page: page.value, per_page: 9, status: 'Open', ...filters.value }
    Object.keys(params).forEach(k => !params[k] && delete params[k])
    const res = await api.get('/treks/', { params })
    treks.value = res.data.treks
    totalPages.value = res.data.pages
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function fetchStats() {
  try {
    const res = await api.get('/treks/stats')
    stats.value = res.data
  } catch (e) {
    console.error('Stats fetch failed', e)
  }
}

function changePage(p) {
  if (p < 1 || p > totalPages.value) return
  page.value = p
  fetchTreks()
}

function clearFilters() {
  filters.value = { search: '', difficulty: '', duration: '', location: '' }
  page.value = 1
  fetchTreks()
}

onMounted(() => {
  fetchTreks()
  fetchStats()
})
</script>
