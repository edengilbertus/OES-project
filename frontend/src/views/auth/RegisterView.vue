<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const form = ref({
  name: '',
  email: '',
  password: '',
  confirmPassword: '',
  role: 'student',
  reg_number: '',
})

const showPassword = ref(false)
const showConfirm = ref(false)
const success = ref(false)

const errors = ref<Record<string, string>>({})

function validate(): boolean {
  errors.value = {}

  if (!form.value.name.trim()) {
    errors.value.name = 'Full name is required.'
  }

  if (!form.value.email.trim()) {
    errors.value.email = 'Email address is required.'
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.value.email)) {
    errors.value.email = 'Please enter a valid email address.'
  }

  if (!form.value.password) {
    errors.value.password = 'Password is required.'
  } else if (form.value.password.length < 6) {
    errors.value.password = 'Password must be at least 6 characters.'
  }

  if (!form.value.confirmPassword) {
    errors.value.confirmPassword = 'Please confirm your password.'
  } else if (form.value.password !== form.value.confirmPassword) {
    errors.value.confirmPassword = 'Passwords do not match.'
  }

  return Object.keys(errors.value).length === 0
}

const passwordStrength = computed(() => {
  const p = form.value.password
  if (!p) return { level: 0, label: '', color: '' }
  if (p.length < 6) return { level: 1, label: 'Weak', color: '#ef4444' }
  if (p.length < 8) return { level: 2, label: 'Fair', color: '#f59e0b' }
  if (/[A-Z]/.test(p) && /[0-9]/.test(p) && p.length >= 8)
    return { level: 4, label: 'Strong', color: '#22c55e' }
  return { level: 3, label: 'Good', color: '#3b82f6' }
})

async function handleRegister() {
  if (!validate()) return

  authStore.error = null
  try {
    await authStore.register({
      name: form.value.name.trim(),
      email: form.value.email.trim().toLowerCase(),
      password: form.value.password,
      role: form.value.role,
      reg_number: form.value.reg_number.trim(),
    })
    success.value = true
    setTimeout(() => router.push('/login'), 2500)
  } catch {
    // error is set on authStore.error
  }
}
</script>

<template>
  <div class="register-page">
    <!-- Left Panel -->
    <div class="left-panel">
      <div class="brand">
        <!-- VU Logo SVG -->
        <div class="brand-logo">
          <svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect width="64" height="64" rx="8" fill="#C62828" />
            <rect x="32" width="32" height="64" rx="8" fill="#1565C0" />
            <text
              x="32"
              y="42"
              text-anchor="middle"
              fill="white"
              font-size="26"
              font-weight="bold"
              font-family="Georgia, serif"
              letter-spacing="-1"
            >VU</text>
          </svg>
        </div>
        <div class="brand-text">
          <span class="brand-name">VICTORIA UNIVERSITY</span>
          <span class="brand-location">Kampala · Uganda</span>
        </div>
      </div>

      <div class="left-content">
        <h1 class="left-heading">Join VClass Today</h1>
        <p class="left-sub">
          Create your account to access exams, course materials, and the full
          Victoria University learning experience.
        </p>

        <ul class="feature-list">
          <li>
            <span class="feature-icon">🎓</span>
            Access your enrolled courses and modules
          </li>
          <li>
            <span class="feature-icon">📝</span>
            Take exams with AI-powered identity verification
          </li>
          <li>
            <span class="feature-icon">📊</span>
            Track your academic performance in real-time
          </li>
          <li>
            <span class="feature-icon">🔒</span>
            Secure, proctored online examination environment
          </li>
        </ul>
      </div>

      <div class="left-footer">
        <span>© 2026 Victoria University, Kampala</span>
      </div>
    </div>

    <!-- Right Panel: Registration Form -->
    <div class="right-panel">
      <div class="form-card">
        <!-- Success state -->
        <div v-if="success" class="success-state">
          <div class="success-icon">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="40"
              height="40"
              viewBox="0 0 24 24"
              fill="none"
              stroke="#22c55e"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
            >
              <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
              <polyline points="22 4 12 14.01 9 11.01" />
            </svg>
          </div>
          <h2 class="success-title">Account Created!</h2>
          <p class="success-text">
            Your VClass account has been created successfully. Redirecting you to
            the login page…
          </p>
        </div>

        <!-- Form -->
        <template v-else>
          <div class="form-header">
            <h2 class="form-title">Create Account</h2>
            <p class="form-subtitle">Fill in your details to get started</p>
          </div>

          <!-- Global error -->
          <div v-if="authStore.error" class="alert-error">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/>
              <line x1="12" y1="16" x2="12.01" y2="16"/>
            </svg>
            {{ authStore.error }}
          </div>

          <form class="register-form" @submit.prevent="handleRegister" novalidate>
            <!-- Role Selector -->
            <div class="field">
              <label class="field-label">I am a</label>
              <div class="role-toggle">
                <button
                  type="button"
                  class="role-btn"
                  :class="{ active: form.role === 'student' }"
                  @click="form.role = 'student'"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M22 10v6M2 10l10-5 10 5-10 5z"/>
                    <path d="M6 12v5c3 3 9 3 12 0v-5"/>
                  </svg>
                  Student
                </button>
                <button
                  type="button"
                  class="role-btn"
                  :class="{ active: form.role === 'lecturer' }"
                  @click="form.role = 'lecturer'"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                    <circle cx="9" cy="7" r="4"/>
                    <path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>
                  </svg>
                  Lecturer
                </button>
              </div>
            </div>

            <!-- Full Name -->
            <div class="field" :class="{ 'has-error': errors.name }">
              <label class="field-label" for="reg-name">Full Name</label>
              <div class="input-wrap">
                <span class="input-icon">
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                    <circle cx="12" cy="7" r="4"/>
                  </svg>
                </span>
                <input
                  id="reg-name"
                  v-model="form.name"
                  type="text"
                  class="field-input"
                  placeholder="e.g. Nambazira Sandrah"
                  autocomplete="name"
                  @input="delete errors.name"
                />
              </div>
              <span v-if="errors.name" class="field-error">{{ errors.name }}</span>
            </div>

            <!-- Registration Number (student only) -->
            <div v-if="form.role === 'student'" class="field" :class="{ 'has-error': errors.reg_number }">
              <label class="field-label" for="reg-number">
                Registration Number
                <span class="field-optional">(optional)</span>
              </label>
              <div class="input-wrap">
                <span class="input-icon">
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="2" y="7" width="20" height="14" rx="2" ry="2"/>
                    <path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>
                  </svg>
                </span>
                <input
                  id="reg-number"
                  v-model="form.reg_number"
                  type="text"
                  class="field-input"
                  placeholder="e.g. VU-BAF-2407-0474-EVE"
                  autocomplete="off"
                />
              </div>
            </div>

            <!-- Email -->
            <div class="field" :class="{ 'has-error': errors.email }">
              <label class="field-label" for="reg-email">Email Address</label>
              <div class="input-wrap">
                <span class="input-icon">
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
                    <polyline points="22,6 12,13 2,6"/>
                  </svg>
                </span>
                <input
                  id="reg-email"
                  v-model="form.email"
                  type="email"
                  class="field-input"
                  placeholder="you@vu.ac.ug"
                  autocomplete="email"
                  @input="delete errors.email"
                />
              </div>
              <span v-if="errors.email" class="field-error">{{ errors.email }}</span>
            </div>

            <!-- Password -->
            <div class="field" :class="{ 'has-error': errors.password }">
              <label class="field-label" for="reg-password">Password</label>
              <div class="input-wrap">
                <span class="input-icon">
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                    <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                  </svg>
                </span>
                <input
                  id="reg-password"
                  v-model="form.password"
                  :type="showPassword ? 'text' : 'password'"
                  class="field-input"
                  placeholder="Minimum 6 characters"
                  autocomplete="new-password"
                  @input="delete errors.password"
                />
                <button
                  type="button"
                  class="input-toggle"
                  @click="showPassword = !showPassword"
                  :aria-label="showPassword ? 'Hide password' : 'Show password'"
                >
                  <svg v-if="!showPassword" xmlns="http://www.w3.org/2000/svg" width="16" height="16"
                    viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                    stroke-linecap="round" stroke-linejoin="round">
                    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                    <circle cx="12" cy="12" r="3"/>
                  </svg>
                  <svg v-else xmlns="http://www.w3.org/2000/svg" width="16" height="16"
                    viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                    stroke-linecap="round" stroke-linejoin="round">
                    <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/>
                    <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/>
                    <line x1="1" y1="1" x2="23" y2="23"/>
                  </svg>
                </button>
              </div>

              <!-- Password strength bar -->
              <div v-if="form.password" class="strength-bar">
                <div class="strength-segments">
                  <div
                    v-for="i in 4"
                    :key="i"
                    class="strength-seg"
                    :style="{
                      background: i <= passwordStrength.level ? passwordStrength.color : '#e5e7eb',
                    }"
                  />
                </div>
                <span class="strength-label" :style="{ color: passwordStrength.color }">
                  {{ passwordStrength.label }}
                </span>
              </div>

              <span v-if="errors.password" class="field-error">{{ errors.password }}</span>
            </div>

            <!-- Confirm Password -->
            <div class="field" :class="{ 'has-error': errors.confirmPassword }">
              <label class="field-label" for="reg-confirm">Confirm Password</label>
              <div class="input-wrap">
                <span class="input-icon">
                  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <polyline points="20 6 9 17 4 12"/>
                  </svg>
                </span>
                <input
                  id="reg-confirm"
                  v-model="form.confirmPassword"
                  :type="showConfirm ? 'text' : 'password'"
                  class="field-input"
                  placeholder="Re-enter your password"
                  autocomplete="new-password"
                  @input="delete errors.confirmPassword"
                />
                <button
                  type="button"
                  class="input-toggle"
                  @click="showConfirm = !showConfirm"
                  :aria-label="showConfirm ? 'Hide password' : 'Show password'"
                >
                  <svg v-if="!showConfirm" xmlns="http://www.w3.org/2000/svg" width="16" height="16"
                    viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                    stroke-linecap="round" stroke-linejoin="round">
                    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                    <circle cx="12" cy="12" r="3"/>
                  </svg>
                  <svg v-else xmlns="http://www.w3.org/2000/svg" width="16" height="16"
                    viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                    stroke-linecap="round" stroke-linejoin="round">
                    <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/>
                    <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/>
                    <line x1="1" y1="1" x2="23" y2="23"/>
                  </svg>
                </button>
              </div>
              <span v-if="errors.confirmPassword" class="field-error">{{ errors.confirmPassword }}</span>
            </div>

            <!-- Submit -->
            <button
              type="submit"
              class="submit-btn"
              :disabled="authStore.loading"
            >
              <span v-if="authStore.loading" class="spinner" />
              <span v-else>Create Account</span>
            </button>
          </form>

          <p class="login-link">
            Already have an account?
            <router-link to="/login" class="link">Sign in here</router-link>
          </p>
        </template>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* ── Page shell ─────────────────────────────────────────────────────────────── */
.register-page {
  display: flex;
  min-height: 100vh;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* ── Left panel ─────────────────────────────────────────────────────────────── */
.left-panel {
  width: 420px;
  min-width: 380px;
  background: linear-gradient(160deg, #0d47a1 0%, #1565c0 50%, #1976d2 100%);
  display: flex;
  flex-direction: column;
  padding: 40px 48px;
  color: #ffffff;
  position: relative;
  overflow: hidden;
}

.left-panel::before {
  content: '';
  position: absolute;
  top: -80px;
  right: -80px;
  width: 300px;
  height: 300px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.05);
}

.left-panel::after {
  content: '';
  position: absolute;
  bottom: -100px;
  left: -60px;
  width: 360px;
  height: 360px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.04);
}

/* ── Brand ──────────────────────────────────────────────────────────────────── */
.brand {
  display: flex;
  align-items: center;
  gap: 14px;
  position: relative;
  z-index: 1;
}

.brand-logo {
  flex-shrink: 0;
}

.brand-text {
  display: flex;
  flex-direction: column;
}

.brand-name {
  font-size: 13px;
  font-weight: 800;
  letter-spacing: 0.08em;
  line-height: 1.25;
  color: rgba(255, 255, 255, 0.95);
}

.brand-location {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.6);
  margin-top: 3px;
}

/* ── Left content ───────────────────────────────────────────────────────────── */
.left-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  position: relative;
  z-index: 1;
  padding: 40px 0;
}

.left-heading {
  font-size: 28px;
  font-weight: 800;
  margin: 0 0 14px;
  letter-spacing: -0.02em;
  line-height: 1.2;
  color: #ffffff;
}

.left-sub {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.75);
  line-height: 1.7;
  margin: 0 0 32px;
}

/* ── Feature list ───────────────────────────────────────────────────────────── */
.feature-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.feature-list li {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  font-size: 13px;
  color: rgba(255, 255, 255, 0.85);
  line-height: 1.5;
}

.feature-icon {
  font-size: 16px;
  flex-shrink: 0;
  margin-top: 1px;
}

/* ── Left footer ────────────────────────────────────────────────────────────── */
.left-footer {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.4);
  position: relative;
  z-index: 1;
}

/* ── Right panel ────────────────────────────────────────────────────────────── */
.right-panel {
  flex: 1;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  background: #f0f2f5;
  padding: 40px 24px;
  overflow-y: auto;
}

/* ── Form card ──────────────────────────────────────────────────────────────── */
.form-card {
  width: 100%;
  max-width: 480px;
  background: #ffffff;
  border-radius: 16px;
  padding: 36px 40px;
  box-shadow:
    0 1px 3px rgba(0, 0, 0, 0.06),
    0 8px 32px rgba(0, 0, 0, 0.08);
}

.form-header {
  margin-bottom: 24px;
}

.form-title {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 6px;
  letter-spacing: -0.02em;
}

.form-subtitle {
  font-size: 13px;
  color: #757575;
  margin: 0;
}

/* ── Alert ──────────────────────────────────────────────────────────────────── */
.alert-error {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px 14px;
  background: #fff5f5;
  border: 1px solid #fecaca;
  border-radius: 8px;
  font-size: 13px;
  color: #c62828;
  margin-bottom: 20px;
  line-height: 1.4;
}

.alert-error svg {
  flex-shrink: 0;
  margin-top: 1px;
}

/* ── Form ───────────────────────────────────────────────────────────────────── */
.register-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* ── Fields ─────────────────────────────────────────────────────────────────── */
.field {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.field-label {
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  display: flex;
  align-items: center;
  gap: 6px;
}

.field-optional {
  font-weight: 400;
  color: #9ca3af;
  font-size: 12px;
}

.input-wrap {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: 12px;
  display: flex;
  align-items: center;
  color: #9ca3af;
  pointer-events: none;
  z-index: 1;
}

.field-input {
  width: 100%;
  height: 42px;
  padding: 0 40px 0 38px;
  border: 1.5px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  color: #1a1a2e;
  background: #fafafa;
  transition:
    border-color 0.15s,
    background 0.15s,
    box-shadow 0.15s;
  outline: none;
  box-sizing: border-box;
}

.field-input:focus {
  border-color: #1565c0;
  background: #ffffff;
  box-shadow: 0 0 0 3px rgba(21, 101, 192, 0.1);
}

.has-error .field-input {
  border-color: #ef4444;
  background: #fff8f8;
}

.has-error .field-input:focus {
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1);
}

.input-toggle {
  position: absolute;
  right: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 6px;
  color: #9ca3af;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: color 0.15s, background 0.15s;
}

.input-toggle:hover {
  color: #1565c0;
  background: #eff6ff;
}

.field-error {
  font-size: 12px;
  color: #ef4444;
  display: flex;
  align-items: center;
  gap: 4px;
}

/* ── Role toggle ────────────────────────────────────────────────────────────── */
.role-toggle {
  display: flex;
  gap: 8px;
}

.role-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 40px;
  border-radius: 8px;
  border: 1.5px solid #e5e7eb;
  background: #fafafa;
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition:
    border-color 0.15s,
    background 0.15s,
    color 0.15s;
}

.role-btn:hover {
  border-color: #1565c0;
  color: #1565c0;
  background: #eff6ff;
}

.role-btn.active {
  border-color: #1565c0;
  background: #e8f0fe;
  color: #1565c0;
  font-weight: 600;
}

/* ── Password strength ──────────────────────────────────────────────────────── */
.strength-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 4px;
}

.strength-segments {
  display: flex;
  gap: 4px;
  flex: 1;
}

.strength-seg {
  flex: 1;
  height: 3px;
  border-radius: 2px;
  transition: background 0.2s;
}

.strength-label {
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;
  min-width: 40px;
  text-align: right;
}

/* ── Submit button ───────────────────────────────────────────────────────────── */
.submit-btn {
  width: 100%;
  height: 44px;
  background: linear-gradient(135deg, #1565c0, #1976d2);
  color: #ffffff;
  border: none;
  border-radius: 9px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  transition:
    background 0.18s,
    box-shadow 0.18s,
    transform 0.1s;
  letter-spacing: 0.02em;
  margin-top: 4px;
}

.submit-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #0d47a1, #1565c0);
  box-shadow: 0 4px 16px rgba(21, 101, 192, 0.35);
}

.submit-btn:active:not(:disabled) {
  transform: translateY(1px);
}

.submit-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.35);
  border-top-color: #ffffff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  flex-shrink: 0;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* ── Login link ─────────────────────────────────────────────────────────────── */
.login-link {
  text-align: center;
  margin: 20px 0 0;
  font-size: 13px;
  color: #757575;
}

.link {
  color: #1565c0;
  font-weight: 600;
  text-decoration: none;
  margin-left: 4px;
  transition: color 0.12s;
}

.link:hover {
  color: #0d47a1;
  text-decoration: underline;
}

/* ── Success state ──────────────────────────────────────────────────────────── */
.success-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 20px 0;
  gap: 16px;
}

.success-icon {
  width: 72px;
  height: 72px;
  background: #f0fdf4;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid #bbf7d0;
}

.success-title {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0;
}

.success-text {
  font-size: 14px;
  color: #6b7280;
  line-height: 1.6;
  margin: 0;
  max-width: 320px;
}

/* ── Responsive: hide left panel on small screens ───────────────────────────── */
@media (max-width: 900px) {
  .left-panel {
    display: none;
  }
}
