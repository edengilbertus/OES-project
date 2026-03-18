<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

interface NavItem {
  label: string
  path: string
  icon: string
  exact?: boolean
}

const studentNav: NavItem[] = [
  {
    label: 'Home',
    path: '/dashboard',
    exact: true,
    icon: `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>`,
  },
  {
    label: 'My Exams',
    path: '/exams',
    icon: `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>`,
  },
  {
    label: 'My Results',
    path: '/results',
    icon: `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>`,
  },
]

const lecturerNav: NavItem[] = [
  {
    label: 'Dashboard',
    path: '/lecturer',
    exact: true,
    icon: `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>`,
  },
  {
    label: 'My Exams',
    path: '/lecturer',
    exact: true,
    icon: `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>`,
  },
  {
    label: 'Create Exam',
    path: '/lecturer/exams/create',
    icon: `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="16"/><line x1="8" y1="12" x2="16" y2="12"/></svg>`,
  },
]

const navItems = computed(() => {
  if (authStore.isStudent) return studentNav
  return lecturerNav
})

function isActive(item: NavItem): boolean {
  if (item.exact) return route.path === item.path
  return route.path.startsWith(item.path)
}

function navigate(path: string) {
  router.push(path)
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <aside class="sidebar">
    <!-- Logo -->
    <div class="sidebar-logo">
      <div class="vu-logo">
        <svg width="48" height="48" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
          <rect width="48" height="48" rx="4" fill="#C62828"/>
          <rect x="24" width="24" height="48" rx="4" fill="#1565C0"/>
          <text x="24" y="30" text-anchor="middle" fill="white" font-size="18" font-weight="bold" font-family="serif">VU</text>
        </svg>
      </div>
      <div class="vu-text">
        <span class="vu-name">VICTORIA<br/>UNIVERSITY</span>
        <span class="vu-location">Kampala · Uganda</span>
      </div>
    </div>

    <div class="sidebar-divider" />

    <!-- Navigation -->
    <nav class="sidebar-nav">
      <ul>
        <li v-for="item in navItems" :key="item.path + item.label">
          <button
            class="nav-item"
            :class="{ active: isActive(item) }"
            @click="navigate(item.path)"
          >
            <span class="nav-icon" v-html="item.icon" />
            <span class="nav-label">{{ item.label }}</span>
            <span v-if="isActive(item)" class="active-indicator" />
          </button>
        </li>
      </ul>
    </nav>

    <!-- Bottom actions -->
    <div class="sidebar-bottom">
      <div class="sidebar-divider" />

      <button class="nav-item settings-item" @click="navigate('/settings')">
        <span class="nav-icon">
          <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="3"/>
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>
          </svg>
        </span>
        <span class="nav-label">Settings</span>
      </button>

      <button class="nav-item logout-item" @click="handleLogout">
        <span class="nav-icon">
          <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <polyline points="16 17 21 12 16 7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
        </span>
        <span class="nav-label">Logout</span>
      </button>

      <div class="sidebar-version">Version 1.0</div>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 260px;
  min-width: 260px;
  height: 100vh;
  background: #ffffff;
  border-right: 1px solid #e8e8e8;
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 0;
  overflow-y: auto;
  overflow-x: hidden;
  flex-shrink: 0;
}

/* ── Logo ─────────────────────────────────────────────────────────────────── */
.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 18px 16px;
}

.vu-logo {
  flex-shrink: 0;
}

.vu-text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.vu-name {
  font-size: 11px;
  font-weight: 700;
  color: #1565C0;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

.vu-location {
  font-size: 10px;
  color: #9e9e9e;
  margin-top: 2px;
}

/* ── Divider ──────────────────────────────────────────────────────────────── */
.sidebar-divider {
  height: 1px;
  background: #f0f0f0;
  margin: 4px 0;
}

/* ── Nav ──────────────────────────────────────────────────────────────────── */
.sidebar-nav {
  flex: 1;
  padding: 8px 0;
}

.sidebar-nav ul {
  list-style: none;
  margin: 0;
  padding: 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  padding: 11px 18px 11px 20px;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 14px;
  font-weight: 400;
  color: #424242;
  text-align: left;
  transition: background 0.15s, color 0.15s;
  position: relative;
  border-left: 3px solid transparent;
  box-sizing: border-box;
}

.nav-item:hover {
  background: #f5f7fa;
  color: #1565C0;
}

.nav-item.active {
  background: #e8f0fe;
  color: #1565C0;
  font-weight: 600;
  border-left-color: #C62828;
}

.nav-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 20px;
  color: inherit;
}

.nav-label {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.active-indicator {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #1565C0;
  flex-shrink: 0;
}

/* ── Bottom ───────────────────────────────────────────────────────────────── */
.sidebar-bottom {
  padding-bottom: 8px;
}

.settings-item {
  color: #616161;
}

.logout-item {
  color: #c62828;
}

.logout-item:hover {
  background: #fff5f5;
  color: #c62828;
}

.sidebar-version {
  text-align: center;
  font-size: 11px;
  color: #bdbdbd;
  padding: 8px 0 4px;
}
</style>
