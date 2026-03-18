<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const email = ref('')
const password = ref('')
const remember = ref(false)
const showPassword = ref(false)
const isLoading = ref(false)
const errorMsg = ref('')

onMounted(() => {
  authStore.init()
})

async function handleLogin() {
  if (!email.value || !password.value) {
    errorMsg.value = 'Please enter your email and password.'
    return
  }

  isLoading.value = true
  errorMsg.value = ''

  try {
    await authStore.login(email.value.trim(), password.value)

    const redirect = route.query.redirect as string | undefined

    if (redirect) {
      router.push(redirect)
    } else if (authStore.isStudent) {
      router.push('/dashboard')
    } else {
      router.push('/lecturer')
    }
  } catch {
    errorMsg.value = authStore.error ?? 'Invalid email or password. Please try again.'
  } finally {
    isLoading.value = false
  }
}

function goToRegister() {
  router.push('/register')
}
</script>

<template>
  <div class="login-page">
    <!-- Left panel — branding -->
    <div class="login-left">
      <div class="brand-content">
        <!-- VU Logo -->
        <div class="vu-logo-mark">
          <svg width="72" height="72" viewBox="0 0 72 72" fill="none" xmlns="http://www.w3.org/2000/svg">
            <rect width="72" height="72" rx="8" fill="#C62828" />
            <rect x="36" width="36" height="72" rx="8" fill="#1565C0" />
            <text
              x="36"
              y="46"
              text-anchor="middle"
              fill="white"
              font-size="28"
              font-weight="bold"
              font-family="Georgia, serif"
            >VU</text>
          </svg>
        </div>

        <h1 class="brand-name">VICTORIA UNIVERSITY</h1>
        <p class="brand-location">Kampala · Uganda</p>

        <div class="brand-divider" />

        <h2 class="brand-system-name">Online Examination System</h2>
        <p class="brand-tagline">
          A secure, AI-proctored examination platform ensuring academic integrity through
          facial verification and real-time monitoring.
        </p>

        <div class="brand-features">
          <div class="feature-item">
            <span class="feature-dot" />
            <span>Face-verified identity checks</span>
          </div>
          <div class="feature-item">
            <span class="feature-dot" />
            <span>Real-time proctoring &amp; flagging</span>
          </div>
          <div class="feature-item">
            <span class="feature-dot" />
            <span>Instant results &amp; analytics</span>
          </div>
        </div>
      </div>

      <div class="brand-footer">Version 1.0 · Academic Year 2025/2026</div>
    </div>

    <!-- Right panel — login form -->
    <div class="login-right">
      <div class="login-card">
        <!-- Card header -->
        <div class="card-header">
          <h2 class="card-title">Welcome back</h2>
          <p class="card-subtitle">Sign in to your VClass account</p>
        </div>

        <!-- Error alert -->
        <div v-if="errorMsg" class="error-alert" role="alert">
          <svg
            xmlns="http://www.w3.org/2000/svg"
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <circle cx="12" cy="12" r="10" />
            <line x1="12" y1="8" x2="12" y2="12" />
            <line x1="12" y1="16" x2="12.01" y2="16" />
          </svg>
          <span>{{ errorMsg }}</span>
        </div>

        <!-- Form -->
        <form class="login-form" @submit.prevent="handleLogin" novalidate>
          <!-- Email -->
          <div class="form-group">
            <label class="form-label" for="email">
              Email address / Username
            </label>
            <div class="input-wrapper">
              <span class="input-icon">
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                >
                  <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z" />
                  <polyline points="22,6 12,13 2,6" />
                </svg>
              </span>
              <input
                id="email"
                v-model="email"
                type="email"
                class="form-input"
                :class="{ 'has-error': errorMsg }"
                placeholder="e.g. student@vu.ac.ug"
                autocomplete="email"
                autofocus
                @keydown.enter="handleLogin"
              />
            </div>
          </div>

          <!-- Password -->
          <div class="form-group">
            <div class="label-row">
              <label class="form-label" for="password">Password</label>
              <a href="#" class="forgot-link" tabindex="-1">Forgot password?</a>
            </div>
            <div class="input-wrapper">
              <span class="input-icon">
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                >
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
                  <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                </svg>
              </span>
              <input
                id="password"
                v-model="password"
                :type="showPassword ? 'text' : 'password'"
                class="form-input"
                :class="{ 'has-error': errorMsg }"
                placeholder="Enter your password"
                autocomplete="current-password"
                @keydown.enter="handleLogin"
              />
              <button
                type="button"
                class="toggle-password"
                :aria-label="showPassword ? 'Hide password' : 'Show password'"
                @click="showPassword = !showPassword"
              >
                <svg
                  v-if="!showPassword"
                  xmlns="http://www.w3.org/2000/svg"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                >
                  <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
                  <circle cx="12" cy="12" r="3" />
                </svg>
                <svg
                  v-else
                  xmlns="http://www.w3.org/2000/svg"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                >
                  <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24" />
                  <line x1="1" y1="1" x2="23" y2="23" />
                </svg>
              </button>
            </div>
          </div>

          <!-- Remember me -->
          <label class="remember-row">
            <input v-model="remember" type="checkbox" class="remember-check" />
            <span class="remember-label">Keep me signed in</span>
          </label>

          <!-- Submit -->
          <button type="submit" class="btn-login" :disabled="isLoading">
            <span v-if="!isLoading">Sign In</span>
            <span v-else class="loading-row">
              <span class="spinner" />
              Signing in…
            </span>
          </button>
        </form>

        <!-- Register link -->
        <p class="register-prompt">
          Don't have an account?
          <button class="register-link" @click="goToRegister">Create account</button>
        </p>

        <!-- Demo hint -->
        <div class="demo-hint">
          <strong>Demo credentials</strong><br />
          Student: student@vu.ac.ug / student123<br />
          Lecturer: lecturer@vu.ac.ug / lecturer123
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* ── Page shell ──────────────────────────────────────────────────────────────── */
.login-page {
  display: flex;
  min-height: 100vh;
  background: #ffffff;
  overflow: hidden;
}

/* ── Left branding panel ────────────────────────────────────────────────────── */
.login-left {
  display: none;
  flex-direction: column;
  justify-content: space-between;
  width: 45%;
  min-width: 400px;
  max-width: 560px;
  background: linear-gradient(160deg, #0d47a1 0%, #1565c0 50%, #1976d2 100%);
  padding: 52px 48px;
  color: #ffffff;
  position: relative;
  overflow: hidden;
}

@media (min-width: 860px) {
  .login-left {
    display: flex;
  }
}

/* Decorative circle */
.login-left::before {
  content: '';
  position: absolute;
  bottom: -120px;
  right: -120px;
  width: 400px;
  height: 400px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.05);
  pointer-events: none;
}

.login-left::after {
  content: '';
  position: absolute;
  top: -60px;
  right: 60px;
  width: 200px;
  height: 200px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.04);
  pointer-events: none;
}

.brand-content {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.vu-logo-mark {
  margin-bottom: 20px;
}

.brand-name {
  font-size: 20px;
  font-weight: 800;
  letter-spacing: 1px;
  margin: 0 0 4px;
  line-height: 1.2;
}

.brand-location {
  font-size: 13px;
  opacity: 0.7;
  margin: 0 0 28px;
  letter-spacing: 0.5px;
}

.brand-divider {
  width: 48px;
  height: 3px;
  background: rgba(255, 255, 255, 0.35);
  border-radius: 2px;
  margin-bottom: 28px;
}

.brand-system-name {
  font-size: 22px;
  font-weight: 700;
  margin: 0 0 14px;
  line-height: 1.3;
}

.brand-tagline {
  font-size: 14px;
  line-height: 1.7;
  opacity: 0.8;
  margin: 0 0 28px;
}

.brand-features {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13px;
  opacity: 0.9;
}

.feature-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #90caf9;
  flex-shrink: 0;
}

.brand-footer {
  font-size: 12px;
  opacity: 0.5;
}

/* ── Right form panel ───────────────────────────────────────────────────────── */
.login-right {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px 40px;
  background: #ffffff;
  min-height: 100vh;
}

/* ── Card ───────────────────────────────────────────────────────────────────── */
.login-card {
  width: 100%;
  max-width: 440px;
  background: #ffffff;
}

.card-header {
  margin-bottom: 28px;
  padding-bottom: 20px;
  border-bottom: 2px solid #f0f2f5;
}

.card-title {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 5px;
  letter-spacing: -0.02em;
}

.card-subtitle {
  font-size: 13.5px;
  color: #9ca3af;
  margin: 0;
}

/* ── Error alert ────────────────────────────────────────────────────────────── */
.error-alert {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 8px;
  padding: 11px 14px;
  margin-bottom: 20px;
  color: #b91c1c;
  font-size: 13px;
  line-height: 1.5;
}

.error-alert svg {
  flex-shrink: 0;
  margin-top: 1px;
}

/* ── Form ───────────────────────────────────────────────────────────────────── */
.login-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 13.5px;
  font-weight: 600;
  color: #374151;
}

.label-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.forgot-link {
  font-size: 12px;
  color: #1565c0;
  text-decoration: none;
  transition: color 0.12s;
}

.forgot-link:hover {
  color: #0d47a1;
  text-decoration: underline;
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  width: 100%;
}

.input-icon {
  position: absolute;
  left: 13px;
  display: flex;
  align-items: center;
  color: #9e9e9e;
  pointer-events: none;
  z-index: 1;
}

.form-input {
  width: 100%;
  height: 46px;
  padding: 0 44px 0 42px;
  border: 1.5px solid #e0e0e0;
  border-radius: 9px;
  font-size: 14px;
  color: #212121;
  background: #fafafa;
  transition:
    border-color 0.15s,
    background 0.15s,
    box-shadow 0.15s;
  outline: none;
  box-sizing: border-box;
}

.form-input:focus {
  border-color: #1565c0;
  background: #ffffff;
  box-shadow: 0 0 0 3px rgba(21, 101, 192, 0.1);
}

.form-input.has-error {
  border-color: #ef4444;
  background: #fff5f5;
}

.form-input::placeholder {
  color: #bdbdbd;
}

.toggle-password {
  position: absolute;
  right: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: none;
  border: none;
  cursor: pointer;
  color: #9e9e9e;
  padding: 0;
  transition: color 0.15s;
}

.toggle-password:hover {
  color: #1565c0;
}

/* ── Remember me ────────────────────────────────────────────────────────────── */
.remember-row {
  display: flex;
  align-items: center;
  gap: 9px;
  cursor: pointer;
  margin-top: -4px;
}

.remember-check {
  width: 16px;
  height: 16px;
  accent-color: #1565c0;
  cursor: pointer;
  flex-shrink: 0;
}

.remember-label {
  font-size: 13px;
  color: #4b5563;
  user-select: none;
}

/* ── Login button ───────────────────────────────────────────────────────────── */
.btn-login {
  width: 100%;
  height: 48px;
  background: #1565c0;
  color: #ffffff;
  border: none;
  border-radius: 9px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition:
    background 0.18s,
    box-shadow 0.18s,
    transform 0.1s;
  letter-spacing: 0.02em;
  margin-top: 6px;
}

.btn-login:hover:not(:disabled) {
  background: #0d47a1;
  box-shadow: 0 4px 16px rgba(21, 101, 192, 0.35);
}



.btn-login:active:not(:disabled) {
  transform: translateY(1px);
}

.btn-login:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.loading-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
}

.spinner {
  width: 16px;
  height: 16px;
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

/* ── Register prompt ────────────────────────────────────────────────────────── */
.register-prompt {
  text-align: center;
  margin: 20px 0 0;
  font-size: 13px;
  color: #757575;
}

.register-link {
  background: none;
  border: none;
  color: #1565c0;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  padding: 0;
  margin-left: 4px;
  transition: color 0.12s;
}

.register-link:hover {
  color: #0d47a1;
  text-decoration: underline;
}

/* ── Demo hint ──────────────────────────────────────────────────────────────── */
.demo-hint {
  margin-top: 16px;
  background: #f0f7ff;
  border: 1px solid #c5d8f8;
  border-radius: 8px;
  padding: 11px 14px;
  font-size: 12px;
  color: #1565c0;
  line-height: 1.7;
}

.demo-hint strong {
  font-weight: 700;
  color: #0d47a1;
}
</style>
