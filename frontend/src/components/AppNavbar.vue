<template>
  <nav class="navbar navbar-expand-lg navbar-tma sticky-top">
    <div class="container">
      <router-link class="navbar-brand" to="/">
        <i class="bi bi-mountain me-2"></i>V2Adventure
      </router-link>
      <button class="navbar-toggler border-0" type="button" @click="navOpen = !navOpen">
        <i class="bi bi-list text-white fs-4"></i>
      </button>

      <div class="navbar-collapse" :class="{ show: navOpen }" id="navMenu">
        <ul class="navbar-nav me-auto">
          <li class="nav-item">
            <router-link class="nav-link" to="/" @click="navOpen = false">Home</router-link>
          </li>
          <li class="nav-item">
            <router-link class="nav-link" to="/" @click="navOpen = false">Treks</router-link>
          </li>
        </ul>

        <ul class="navbar-nav ms-auto align-items-center gap-2">
          <template v-if="!auth.isLoggedIn">
            <li class="nav-item">
              <router-link class="nav-link" to="/login" @click="navOpen = false">Login</router-link>
            </li>
            <li class="nav-item">
              <router-link class="btn btn-sm btn-warning fw-semibold px-3" to="/register"
                @click="navOpen = false">
                Register
              </router-link>
            </li>
          </template>

          <template v-else>
            <li class="nav-item">
              <router-link class="nav-link" :to="dashboardLink" @click="navOpen = false">
                <i class="bi bi-speedometer2 me-1"></i>Dashboard
              </router-link>
            </li>

            <!-- Pure Vue dropdown — no Bootstrap JS dependency -->
            <li class="nav-item position-relative" v-click-outside="closeDropdown">
              <a class="nav-link d-flex align-items-center gap-2 cursor-pointer"
                @click.prevent="dropdownOpen = !dropdownOpen">
                <div class="rounded-circle bg-warning text-dark d-flex align-items-center
                  justify-content-center fw-bold flex-shrink-0"
                  style="width:32px;height:32px;font-size:0.85rem">
                  {{ initials }}
                </div>
                <span>{{ auth.user?.name }}</span>
                <i class="bi bi-chevron-down small" style="transition:transform 0.2s"
                  :style="dropdownOpen ? 'transform:rotate(180deg)' : ''"></i>
              </a>

              <!-- Dropdown menu -->
              <ul v-if="dropdownOpen"
                class="dropdown-menu dropdown-menu-end show position-absolute"
                style="top:100%;right:0;min-width:200px;z-index:1050">
                <li>
                  <span class="dropdown-item-text text-muted small">
                    {{ auth.user?.email }}
                  </span>
                </li>
                <li><hr class="dropdown-divider my-1"></li>
                <li v-if="auth.isUser">
                  <router-link class="dropdown-item" to="/profile" @click="closeDropdown">
                    <i class="bi bi-person me-2"></i>Profile
                  </router-link>
                </li>
                <li>
                  <a class="dropdown-item text-danger" href="#" @click.prevent="logout">
                    <i class="bi bi-box-arrow-right me-2"></i>Logout
                  </a>
                </li>
              </ul>
            </li>
          </template>
        </ul>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const navOpen = ref(false)
const dropdownOpen = ref(false)

const initials = computed(() => {
  const name = auth.user?.name || ''
  return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
})

const dashboardLink = computed(() => {
  if (auth.isAdmin) return '/admin'
  if (auth.isStaff) return '/staff'
  return '/dashboard'
})

function closeDropdown() {
  dropdownOpen.value = false
}

function logout() {
  closeDropdown()
  navOpen.value = false
  auth.logout()
  router.push('/login')
}

// Custom directive: close dropdown when clicking outside
const vClickOutside = {
  mounted(el, binding) {
    el._clickOutside = (e) => {
      if (!el.contains(e.target)) binding.value()
    }
    document.addEventListener('click', el._clickOutside)
  },
  unmounted(el) {
    document.removeEventListener('click', el._clickOutside)
  },
}
</script>

<style scoped>
.cursor-pointer { cursor: pointer; }
</style>
