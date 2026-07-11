import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// Public views
import HomeView from '@/views/HomeView.vue'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import TrekDetailView from '@/views/TrekDetailView.vue'

// User views
import UserDashboard from '@/views/user/Dashboard.vue'
import UserBookings from '@/views/user/Bookings.vue'
import UserHistory from '@/views/user/History.vue'
import UserProfile from '@/views/user/Profile.vue'

// Admin views
import AdminDashboard from '@/views/admin/Dashboard.vue'
import AdminTreks from '@/views/admin/Treks.vue'
import AdminStaff from '@/views/admin/Staff.vue'
import AdminUsers from '@/views/admin/Users.vue'
import AdminBookings from '@/views/admin/Bookings.vue'
import AdminReports from '@/views/admin/Reports.vue'

// Staff views
import StaffDashboard from '@/views/staff/Dashboard.vue'
import StaffTreks from '@/views/staff/Treks.vue'
import StaffParticipants from '@/views/staff/Participants.vue'

const routes = [
  // Public
  { path: '/', name: 'home', component: HomeView },
  { path: '/login', name: 'login', component: LoginView, meta: { guestOnly: true } },
  { path: '/register', name: 'register', component: RegisterView, meta: { guestOnly: true } },
  { path: '/treks/:id', name: 'trek-detail', component: TrekDetailView },

  // User
  {
    path: '/dashboard',
    name: 'user-dashboard',
    component: UserDashboard,
    meta: { requiresAuth: true, role: 'user' },
  },
  {
    path: '/my-bookings',
    name: 'user-bookings',
    component: UserBookings,
    meta: { requiresAuth: true, role: 'user' },
  },
  {
    path: '/history',
    name: 'user-history',
    component: UserHistory,
    meta: { requiresAuth: true, role: 'user' },
  },
  {
    path: '/profile',
    name: 'user-profile',
    component: UserProfile,
    meta: { requiresAuth: true, role: 'user' },
  },

  // Admin
  {
    path: '/admin',
    name: 'admin-dashboard',
    component: AdminDashboard,
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/treks',
    name: 'admin-treks',
    component: AdminTreks,
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/staff',
    name: 'admin-staff',
    component: AdminStaff,
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/users',
    name: 'admin-users',
    component: AdminUsers,
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/bookings',
    name: 'admin-bookings',
    component: AdminBookings,
    meta: { requiresAuth: true, role: 'admin' },
  },
  {
    path: '/admin/reports',
    name: 'admin-reports',
    component: AdminReports,
    meta: { requiresAuth: true, role: 'admin' },
  },

  // Staff
  {
    path: '/staff',
    name: 'staff-dashboard',
    component: StaffDashboard,
    meta: { requiresAuth: true, role: 'staff' },
  },
  {
    path: '/staff/treks',
    name: 'staff-treks',
    component: StaffTreks,
    meta: { requiresAuth: true, role: 'staff' },
  },
  {
    path: '/staff/treks/:id/participants',
    name: 'staff-participants',
    component: StaffParticipants,
    meta: { requiresAuth: true, role: 'staff' },
  },

  // Catch-all
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  auth.initAuth()

  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }

  if (to.meta.guestOnly && auth.isLoggedIn) {
    // Redirect to role-appropriate dashboard
    if (auth.isAdmin) return next({ name: 'admin-dashboard' })
    if (auth.isStaff) return next({ name: 'staff-dashboard' })
    return { name: 'user-dashboard' }
  }

  if (to.meta.role && auth.isLoggedIn && auth.userRole !== to.meta.role) {
    if (auth.isAdmin) return next({ name: 'admin-dashboard' })
    if (auth.isStaff) return next({ name: 'staff-dashboard' })
    return { name: 'user-dashboard' }
  }

})

export default router
