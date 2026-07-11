<template>
  <div class="card trek-card h-100">
    <div class="card-header d-flex justify-content-between align-items-start">
      <div>
        <h6 class="mb-0 fw-bold">{{ trek.name }}</h6>
        <small class="opacity-75"><i class="bi bi-geo-alt me-1"></i>{{ trek.location }}</small>
      </div>
      <span :class="`badge badge-${trek.difficulty.toLowerCase()} ms-2`">
        {{ trek.difficulty }}
      </span>
    </div>
    <div class="card-body d-flex flex-column">
      <p class="text-muted small mb-3 flex-grow-1">
        {{ trek.description?.slice(0, 100) || 'No description available.' }}
        <span v-if="trek.description?.length > 100">...</span>
      </p>

      <div class="row g-2 mb-3">
        <div class="col-6">
          <div class="d-flex align-items-center gap-1 text-muted small">
            <i class="bi bi-calendar3" style="color:var(--tma-primary)"></i>
            <span>{{ trek.duration }} days</span>
          </div>
        </div>
        <div class="col-6">
          <div class="d-flex align-items-center gap-1 text-muted small">
            <i class="bi bi-people" style="color:var(--tma-primary)"></i>
            <span>{{ trek.available_slots }} slots left</span>
          </div>
        </div>
        <div class="col-6" v-if="trek.start_date">
          <div class="d-flex align-items-center gap-1 text-muted small">
            <i class="bi bi-play-circle" style="color:var(--tma-primary)"></i>
            <span>{{ formatDate(trek.start_date) }}</span>
          </div>
        </div>
        <div class="col-6" v-if="trek.price > 0">
          <div class="d-flex align-items-center gap-1 text-muted small">
            <i class="bi bi-currency-rupee" style="color:var(--tma-primary)"></i>
            <span>₹{{ trek.price.toLocaleString() }}</span>
          </div>
        </div>
      </div>

      <div class="d-flex justify-content-between align-items-center">
        <span :class="`badge badge-${trek.status.toLowerCase()}`">{{ trek.status }}</span>
        <router-link :to="`/treks/${trek.id}`" class="btn btn-sm btn-tma">
          View Details <i class="bi bi-arrow-right ms-1"></i>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({ trek: Object })

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}
</script>
