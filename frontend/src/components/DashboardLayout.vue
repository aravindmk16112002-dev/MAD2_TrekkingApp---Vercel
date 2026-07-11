<template>
  <div class="d-flex">
    <!-- Sidebar -->
    <nav class="sidebar d-flex flex-column">
      <div class="px-3 py-4 border-bottom border-white border-opacity-25">
        <router-link to="/" class="text-decoration-none text-white">
          <div class="d-flex align-items-center gap-2">
            <i class="bi bi-mountain fs-4 text-warning"></i>
            <span class="fw-bold fs-5">V2Adventure</span>
          </div>
        </router-link>
        <div class="mt-2 small text-white-50">{{ roleLabel }}</div>
      </div>

      <div class="flex-grow-1 py-3">
        <ul class="nav flex-column">
          <li v-for="item in navItems" :key="item.to" class="nav-item">
            <router-link :to="item.to" class="nav-link">
              <i :class="`bi ${item.icon}`"></i>{{ item.label }}
            </router-link>
          </li>
        </ul>
      </div>

      <div class="px-3 py-3 border-top border-white border-opacity-25">
        <div class="d-flex align-items-center gap-2 mb-2">
          <div class="rounded-circle bg-warning text-dark d-flex align-items-center
            justify-content-center fw-bold flex-shrink-0"
            style="width:36px;height:36px;font-size:0.85rem">
            {{ initials }}
          </div>
          <div class="overflow-hidden">
            <div class="text-white fw-semibold text-truncate small">{{ auth.user?.name }}</div>
            <div class="text-white-50 text-truncate" style="font-size:0.75rem">{{ auth.user?.email }}</div>
          </div>
        </div>
        <button class="btn btn-sm btn-outline-light w-100" @click="logout">
          <i class="bi bi-box-arrow-right me-1"></i>Logout
        </button>
      </div>
    </nav>

    <!-- Main content -->
    <main class="main-content flex-grow-1">
      <slot />
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const initials = computed(() => {
  const name = auth.user?.name || ''
  return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
})

const roleLabel = computed(() => {
  if (auth.isAdmin) return 'Administrator'
  if (auth.isStaff) return 'Trek Staff'
  return 'Trekker'
})

const adminNav = [
  { to: '/admin', icon: 'bi-speedometer2', label: 'Dashboard' },
  { to: '/admin/treks', icon: 'bi-map', label: 'Treks' },
  { to: '/admin/staff', icon: 'bi-people', label: 'Staff' },
  { to: '/admin/users', icon: 'bi-person-lines-fill', label: 'Users' },
  { to: '/admin/bookings', icon: 'bi-journal-check', label: 'Bookings' },
  { to: '/admin/reports', icon: 'bi-bar-chart-line', label: 'Reports' },
]

const staffNav = [
  { to: '/staff', icon: 'bi-speedometer2', label: 'Dashboard' },
  { to: '/staff/treks', icon: 'bi-map', label: 'My Treks' },
]

const userNav = [
  { to: '/dashboard', icon: 'bi-speedometer2', label: 'Dashboard' },
  { to: '/my-bookings', icon: 'bi-journal-check', label: 'My Bookings' },
  { to: '/history', icon: 'bi-clock-history', label: 'Trek History' },
  { to: '/profile', icon: 'bi-person-circle', label: 'Profile' },
  { to: '/', icon: 'bi-search', label: 'Browse Treks' },
]

const navItems = computed(() => {
  if (auth.isAdmin) return adminNav
  if (auth.isStaff) return staffNav
  return userNav
})

function logout() {
  auth.logout()
  router.push('/login')
}
</script>
