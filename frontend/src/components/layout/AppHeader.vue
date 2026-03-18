<script setup lang="ts">
import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()

const displayName = computed(() => {
  if (!auth.user) return ''
  const parts = auth.user.name.trim().split(' ')
  if (parts.length >= 2) {
    return `${parts[0]!.toUpperCase()} ${parts.slice(1).join(' ')}`
  }
  return auth.user.name.toUpperCase()
})

const roleLabel = computed(() => {
  switch (auth.user?.role) {
    case 'student':
      return 'VClass Student'
    case 'lecturer':
      return 'VClass Lecturer'
    case 'admin':
      return 'VClass Admin'
    default:
      return 'VClass'
  }
})

const avatarInitials = computed(() => {
  if (!auth.user) return '?'
  const parts = auth.user.name.trim().split(' ')
  if (parts.length >= 2) {
    const first = parts[0]?.[0] ?? ''
    const last = parts[parts.length - 1]?.[0] ?? ''
    return (first + last).toUpperCase()
  }
  return auth.user.name.substring(0, 2).toUpperCase()
})

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <header class="app-header">
    <!-- Left: User identity -->
    <div class="header-identity">
      <span class="header-name">{{ displayName }}</span>
      <span class="header-sep" v-if="auth.user?.reg_number || roleLabel">|</span>
      <span class="header-meta" v-if="auth.user?.reg_number">
        {{ auth.user.reg_number }}
        <span class="header-bullet">•</span>
      </span>
      <span class="header-role">{{ roleLabel }}</span>
    </div>

    <!-- Right: Actions + Avatar -->
    <div class="header-actions">
      <!-- Notification bell -->
      <button class="header-icon-btn" title="Notifications" aria-label="Notifications">
        <svg
          xmlns="http://www.w3.org/2000/svg"
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
          <path d="M13.73 21a2 2 0 0 1-3.46 0" />
        </svg>
      </button>

      <!-- Avatar with dropdown -->
      <div class="header-avatar-wrapper">
        <button class="header-avatar" :title="auth.user?.name" @click.stop>
          <span class="avatar-initials">{{ avatarInitials }}</span>
        </button>

        <div class="avatar-dropdown">
          <div class="dropdown-user-info">
            <div class="dropdown-name">{{ auth.user?.name }}</div>
            <div class="dropdown-email">{{ auth.user?.email }}</div>
          </div>
          <div class="dropdown-divider" />
          <button class="dropdown-item" @click="handleLogout">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="15"
              height="15"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            >
              <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
              <polyline points="16 17 21 12 16 7" />
              <line x1="21" y1="12" x2="9" y2="12" />
            </svg>
            Logout
          </button>
        </div>
      </div>
    </div>
  </header>
</template>

<style scoped>
.app-header {
  position: sticky;
  top: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 56px;
  padding: 0 24px;
  background: #ffffff;
  border-bottom: 1px solid #e8eaed;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
}

/* ── Identity ───────────────────────────────────────────────────────────────── */
.header-identity {
  display: flex;
  align-items: center;
  gap: 6px;
  flex: 1;
  min-width: 0;
}

.header-name {
  font-weight: 700;
  font-size: 14px;
  color: #1a1a2e;
  white-space: nowrap;
  letter-spacing: 0.01em;
}

.header-sep {
  color: #9e9e9e;
  font-weight: 300;
  font-size: 16px;
  line-height: 1;
  margin: 0 2px;
}

.header-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #616161;
  white-space: nowrap;
}

.header-bullet {
  color: #bdbdbd;
}

.header-role {
  font-size: 13px;
  color: #616161;
  white-space: nowrap;
}

/* ── Actions ────────────────────────────────────────────────────────────────── */
.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.header-icon-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  color: #5f6368;
  background: transparent;
  transition:
    background 0.15s,
    color 0.15s;
  cursor: pointer;
  border: none;
}

.header-icon-btn:hover {
  background: #f1f3f4;
  color: #1565c0;
}

/* ── Avatar ─────────────────────────────────────────────────────────────────── */
.header-avatar-wrapper {
  position: relative;
}

.header-avatar-wrapper:hover .avatar-dropdown,
.header-avatar-wrapper:focus-within .avatar-dropdown {
  opacity: 1;
  transform: translateY(0);
  pointer-events: all;
  visibility: visible;
}

.header-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, #1565c0, #42a5f5);
  border: 2px solid #e3f2fd;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition:
    border-color 0.15s,
    box-shadow 0.15s;
}

.header-avatar:hover {
  border-color: #1565c0;
  box-shadow: 0 0 0 3px rgba(21, 101, 192, 0.15);
}

.avatar-initials {
  font-size: 13px;
  font-weight: 700;
  color: #ffffff;
  letter-spacing: 0.03em;
  pointer-events: none;
}

/* ── Dropdown ───────────────────────────────────────────────────────────────── */
.avatar-dropdown {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  min-width: 220px;
  background: #ffffff;
  border: 1px solid #e0e0e0;
  border-radius: 10px;
  box-shadow:
    0 4px 20px rgba(0, 0, 0, 0.12),
    0 1px 4px rgba(0, 0, 0, 0.06);
  opacity: 0;
  transform: translateY(-6px);
  pointer-events: none;
  visibility: hidden;
  transition:
    opacity 0.18s ease,
    transform 0.18s ease;
  z-index: 200;
  overflow: hidden;
}

.dropdown-user-info {
  padding: 14px 16px 12px;
}

.dropdown-name {
  font-weight: 600;
  font-size: 13px;
  color: #212121;
  margin-bottom: 2px;
}

.dropdown-email {
  font-size: 12px;
  color: #757575;
}

.dropdown-divider {
  height: 1px;
  background: #f0f0f0;
  margin: 0;
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 11px 16px;
  font-size: 13px;
  color: #424242;
  background: transparent;
  border: none;
  cursor: pointer;
  text-align: left;
  transition: background 0.12s;
}

.dropdown-item:hover {
  background: #fff3f3;
  color: #c62828;
}

.dropdown-item svg {
  flex-shrink: 0;
  opacity: 0.75;
}

.dropdown-item:hover svg {
  opacity: 1;
}
</style>
