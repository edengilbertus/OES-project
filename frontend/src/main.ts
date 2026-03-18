import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import piniaPluginPersistedstate from 'pinia-plugin-persistedstate'
import axios from 'axios'

import App from './App.vue'
import router from './router'

// ── Axios defaults ─────────────────────────────────────────────────────────────
axios.defaults.baseURL = 'http://localhost:5000'
axios.defaults.headers.common['Content-Type'] = 'application/json'

// Attach JWT token to every request if present
axios.interceptors.request.use((config) => {
  const token = localStorage.getItem('oes_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 globally — clear token and redirect to login
axios.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('oes_token')
      localStorage.removeItem('oes_auth')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  },
)

// ── Pinia ──────────────────────────────────────────────────────────────────────
const pinia = createPinia()
pinia.use(piniaPluginPersistedstate)

// ── App ────────────────────────────────────────────────────────────────────────
const app = createApp(App)

app.use(pinia)
app.use(router)

app.mount('#app')
