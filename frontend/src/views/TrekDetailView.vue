<template>
  <div>
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border spinner-tma" role="status"></div>
    </div>
    <div v-else-if="!trek" class="container py-5 text-center">
      <i class="bi bi-exclamation-triangle display-1 text-warning"></i>
      <h3 class="mt-3">Trek not found</h3>
      <router-link to="/" class="btn btn-tma mt-3">Back to Treks</router-link>
    </div>
    <div v-else>
      <!-- Header -->
      <div class="py-5" style="background: linear-gradient(135deg, #1b4332, #2d6a4f)">
        <div class="container text-white">
          <router-link to="/" class="text-white-50 text-decoration-none small">
            <i class="bi bi-arrow-left me-1"></i>Back to Treks
          </router-link>
          <h1 class="fw-bold mt-2 mb-1">{{ trek.name }}</h1>
          <div class="d-flex flex-wrap gap-3 align-items-center">
            <span><i class="bi bi-geo-alt me-1 text-warning"></i>{{ trek.location }}</span>
            <span :class="`badge badge-${trek.difficulty.toLowerCase()} fs-6`">
              {{ trek.difficulty }}
            </span>
            <span :class="`badge badge-${trek.status.toLowerCase()} fs-6`">
              {{ trek.status }}
            </span>
          </div>
        </div>
      </div>

      <div class="container py-5">
        <div class="row g-4">
          <!-- Details -->
          <div class="col-lg-8">
            <div class="card border-0 shadow-sm rounded-4 mb-4">
              <div class="card-body p-4">
                <h5 class="fw-bold mb-3">About This Trek</h5>
                <p class="text-muted">{{ trek.description || 'No description provided.' }}</p>

                <div class="row g-3 mt-2">
                  <div class="col-sm-6 col-md-4">
                    <div class="d-flex align-items-center gap-2">
                      <div class="stat-icon bg-success bg-opacity-10">
                        <i class="bi bi-calendar3 text-success"></i>
                      </div>
                      <div>
                        <div class="small text-muted">Duration</div>
                        <div class="fw-semibold">{{ trek.duration }} days</div>
                      </div>
                    </div>
                  </div>
                  <div class="col-sm-6 col-md-4">
                    <div class="d-flex align-items-center gap-2">
                      <div class="stat-icon bg-primary bg-opacity-10">
                        <i class="bi bi-people text-primary"></i>
                      </div>
                      <div>
                        <div class="small text-muted">Available Slots</div>
                        <div class="fw-semibold">{{ trek.available_slots }} / {{ trek.total_slots }}</div>
                      </div>
                    </div>
                  </div>
                  <div class="col-sm-6 col-md-4" v-if="trek.altitude">
                    <div class="d-flex align-items-center gap-2">
                      <div class="stat-icon bg-warning bg-opacity-10">
                        <i class="bi bi-arrow-up text-warning"></i>
                      </div>
                      <div>
                        <div class="small text-muted">Altitude</div>
                        <div class="fw-semibold">{{ trek.altitude }}</div>
                      </div>
                    </div>
                  </div>
                  <div class="col-sm-6 col-md-4" v-if="trek.start_date">
                    <div class="d-flex align-items-center gap-2">
                      <div class="stat-icon bg-info bg-opacity-10">
                        <i class="bi bi-play-circle text-info"></i>
                      </div>
                      <div>
                        <div class="small text-muted">Start Date</div>
                        <div class="fw-semibold">{{ formatDate(trek.start_date) }}</div>
                      </div>
                    </div>
                  </div>
                  <div class="col-sm-6 col-md-4" v-if="trek.end_date">
                    <div class="d-flex align-items-center gap-2">
                      <div class="stat-icon bg-danger bg-opacity-10">
                        <i class="bi bi-stop-circle text-danger"></i>
                      </div>
                      <div>
                        <div class="small text-muted">End Date</div>
                        <div class="fw-semibold">{{ formatDate(trek.end_date) }}</div>
                      </div>
                    </div>
                  </div>
                  <div class="col-sm-6 col-md-4" v-if="trek.price > 0">
                    <div class="d-flex align-items-center gap-2">
                      <div class="stat-icon bg-success bg-opacity-10">
                        <i class="bi bi-currency-rupee text-success"></i>
                      </div>
                      <div>
                        <div class="small text-muted">Price</div>
                        <div class="fw-semibold">₹{{ trek.price.toLocaleString() }}</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="trek.meeting_point || trek.what_to_bring"
              class="card border-0 shadow-sm rounded-4">
              <div class="card-body p-4">
                <div v-if="trek.meeting_point" class="mb-3">
                  <h6 class="fw-bold"><i class="bi bi-pin-map me-2 text-success"></i>Meeting Point</h6>
                  <p class="text-muted mb-0">{{ trek.meeting_point }}</p>
                </div>
                <div v-if="trek.what_to_bring">
                  <h6 class="fw-bold"><i class="bi bi-bag me-2 text-warning"></i>What to Bring</h6>
                  <p class="text-muted mb-0" style="white-space:pre-line">{{ trek.what_to_bring }}</p>
                </div>
              </div>
            </div>
          </div>

          <!-- Booking Panel -->
          <div class="col-lg-4">
            <div class="card border-0 shadow-sm rounded-4 sticky-top" style="top:80px">
              <div class="card-body p-4">
                <div v-if="trek.price > 0" class="text-center mb-3">
                  <span class="display-6 fw-bold" style="color:var(--tma-primary)">
                    ₹{{ trek.price.toLocaleString() }}
                  </span>
                  <span class="text-muted">/person</span>
                </div>

                <div v-if="bookingSuccess" class="alert alert-success py-2 text-center">
                  <i class="bi bi-check-circle me-1"></i>Booked successfully!
                </div>
                <div v-if="bookingError" class="alert alert-danger py-2 text-center small">
                  {{ bookingError }}
                </div>

                <template v-if="trek.status === 'Open'">
                  <template v-if="auth.isLoggedIn && auth.isUser">
                    <div class="mb-3">
                      <label class="form-label fw-semibold">Participants</label>
                      <input v-model.number="participants" type="number" class="form-control"
                        min="1" :max="trek.available_slots" />
                    </div>
                    <div v-if="trek.price > 0" class="d-flex justify-content-between mb-3">
                      <span class="text-muted">Total</span>
                      <span class="fw-bold">₹{{ (trek.price * participants).toLocaleString() }}</span>
                    </div>
                    <button class="btn btn-tma w-100 py-2 fw-semibold"
                      @click="bookTrek" :disabled="booking || alreadyBooked">
                      <span v-if="booking" class="spinner-border spinner-border-sm me-2"></span>
                      {{ alreadyBooked ? 'Already Booked' : 'Book Now' }}
                    </button>
                  </template>
                  <template v-else-if="!auth.isLoggedIn">
                    <p class="text-muted text-center small mb-3">Login to book this trek</p>
                    <router-link :to="`/login?redirect=/treks/${trek.id}`"
                      class="btn btn-tma w-100 py-2 fw-semibold">
                      Login to Book
                    </router-link>
                  </template>
                </template>
                <div v-else class="alert alert-secondary text-center py-2 mb-0">
                  <i class="bi bi-lock me-1"></i>Trek is {{ trek.status }}
                </div>

                <div class="mt-3 pt-3 border-top">
                  <div class="d-flex justify-content-between text-muted small">
                    <span>Slots available</span>
                    <span class="fw-semibold text-dark">{{ trek.available_slots }}</span>
                  </div>
                  <div v-if="trek.assigned_staff_name"
                    class="d-flex justify-content-between text-muted small mt-1">
                    <span>Trek Guide</span>
                    <span class="fw-semibold text-dark">{{ trek.assigned_staff_name }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const auth = useAuthStore()
const trek = ref(null)
const loading = ref(true)
const participants = ref(1)
const booking = ref(false)
const bookingSuccess = ref(false)
const bookingError = ref('')
const alreadyBooked = ref(false)

async function fetchTrek() {
  try {
    const res = await api.get(`/treks/${route.params.id}`)
    trek.value = res.data
  } catch { trek.value = null }
  finally { loading.value = false }
}

async function checkExistingBooking() {
  if (!auth.isUser) return
  try {
    const res = await api.get('/user/bookings')
    alreadyBooked.value = res.data.bookings.some(
      b => b.trek_id === trek.value.id && b.status === 'Booked'
    )
  } catch {}
}

async function bookTrek() {
  bookingError.value = ''
  booking.value = true
  try {
    await api.post('/user/bookings', { trek_id: trek.value.id, participants: participants.value })
    bookingSuccess.value = true
    alreadyBooked.value = true
    trek.value.available_slots -= participants.value
  } catch (e) {
    bookingError.value = e.response?.data?.error || 'Booking failed'
  } finally {
    booking.value = false
  }
}

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' })
}

onMounted(async () => {
  await fetchTrek()
  if (trek.value) checkExistingBooking()
})
</script>
