<template>
  <DashboardLayout>
    <div>
      <h4 class="fw-bold mb-1">User Management</h4>
      <p class="text-muted mb-4">View and manage registered trekkers</p>

      <div class="mb-3">
        <div class="input-group" style="max-width:360px">
          <span class="input-group-text"><i class="bi bi-search"></i></span>
          <input v-model="search" type="text" class="form-control"
            placeholder="Search users..." @input="debouncedFetch" />
        </div>
      </div>

      <div v-if="toast" class="alert alert-success alert-dismissible py-2">
        {{ toast }}<button type="button" class="btn-close" @click="toast=''"></button>
      </div>

      <div class="card border-0 shadow-sm rounded-4">
        <div class="card-body p-0">
          <div v-if="loading" class="text-center py-5">
            <div class="spinner-border spinner-tma"></div>
          </div>
          <div v-else-if="users.length === 0" class="text-center py-5 text-muted">
            <i class="bi bi-people display-3"></i>
            <p class="mt-3">No users found.</p>
          </div>
          <div v-else class="table-responsive">
            <table class="table table-hover mb-0">
              <thead class="table-tma">
                <tr>
                  <th>#</th><th>Name</th><th>Email</th><th>Phone</th>
                  <th>Joined</th><th>Status</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="u in users" :key="u.id">
                  <td class="text-muted small">{{ u.id }}</td>
                  <td class="fw-semibold">{{ u.name }}</td>
                  <td>{{ u.email }}</td>
                  <td>{{ u.phone || '—' }}</td>
                  <td class="small">{{ formatDate(u.created_at) }}</td>
                  <td>
                    <span v-if="u.is_blacklisted" class="badge bg-danger">Blacklisted</span>
                    <span v-else-if="!u.is_active" class="badge bg-secondary">Inactive</span>
                    <span v-else class="badge bg-success">Active</span>
                  </td>
                  <td>
                    <div class="d-flex gap-1">
                      <button class="btn btn-sm"
                        :class="u.is_active ? 'btn-outline-warning' : 'btn-outline-success'"
                        @click="toggleActive(u.id)"
                        :title="u.is_active ? 'Deactivate' : 'Activate'">
                        <i :class="`bi bi-${u.is_active ? 'pause' : 'play'}-circle`"></i>
                      </button>
                      <button class="btn btn-sm"
                        :class="u.is_blacklisted ? 'btn-outline-success' : 'btn-outline-danger'"
                        @click="toggleBlacklist(u.id)"
                        :title="u.is_blacklisted ? 'Remove Blacklist' : 'Blacklist'">
                        <i :class="`bi bi-${u.is_blacklisted ? 'check' : 'slash'}-circle`"></i>
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </DashboardLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import DashboardLayout from '@/components/DashboardLayout.vue'
import api from '@/api'

const users = ref([])
const loading = ref(true)
const toast = ref('')
const search = ref('')

function formatDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

let debounceTimer = null
function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchUsers, 400)
}

async function fetchUsers() {
  loading.value = true
  try {
    const params = search.value ? { search: search.value } : {}
    const res = await api.get('/admin/users', { params })
    users.value = res.data.users
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

async function toggleActive(id) {
  try {
    const res = await api.post(`/admin/users/${id}/toggle-active`)
    toast.value = res.data.message
    fetchUsers()
  } catch (e) { alert(e.response?.data?.error || 'Failed') }
}

async function toggleBlacklist(id) {
  try {
    const res = await api.post(`/admin/users/${id}/toggle-blacklist`)
    toast.value = res.data.message
    fetchUsers()
  } catch (e) { alert(e.response?.data?.error || 'Failed') }
}

onMounted(fetchUsers)
</script>
