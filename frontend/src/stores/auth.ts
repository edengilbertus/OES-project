import { defineStore } from 'pinia'
import axios from 'axios'

export interface User {
  id: number
  name: string
  email: string
  role: 'student' | 'lecturer' | 'admin'
  reg_number: string
  has_face: boolean
}

interface AuthState {
  user: User | null
  token: string | null
  loading: boolean
  error: string | null
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    user: null,
    token: null,
    loading: false,
    error: null,
  }),

  persist: {
    key: 'oes_auth',
    storage: localStorage,
    pick: ['user', 'token'],
  },

  getters: {
    isLoggedIn: (state): boolean => !!state.token && !!state.user,
    isStudent: (state): boolean => state.user?.role === 'student',
    isLecturer: (state): boolean => state.user?.role === 'lecturer',
    isAdmin: (state): boolean => state.user?.role === 'admin',
    isStaff: (state): boolean =>
      state.user?.role === 'lecturer' || state.user?.role === 'admin',
    displayName: (state): string => state.user?.name ?? '',
    greeting(): string {
      const hour = new Date().getHours()
      if (hour < 12) return 'Good morning'
      if (hour < 17) return 'Good afternoon'
      return 'Good evening'
    },
  },

  actions: {
    // ── Sync axios header whenever token changes ──────────────────────────────
    _syncHeader() {
      if (this.token) {
        axios.defaults.headers.common['Authorization'] = `Bearer ${this.token}`
        localStorage.setItem('oes_token', this.token)
      } else {
        delete axios.defaults.headers.common['Authorization']
        localStorage.removeItem('oes_token')
      }
    },

    // ── Login ─────────────────────────────────────────────────────────────────
    async login(email: string, password: string): Promise<void> {
      this.loading = true
      this.error = null
      try {
        const { data } = await axios.post('/api/auth/login', { email, password })
        this.token = data.token
        this.user = data.user
        this._syncHeader()
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Login failed. Please try again.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Register ──────────────────────────────────────────────────────────────
    async register(payload: {
      name: string
      email: string
      password: string
      role?: string
      reg_number?: string
    }): Promise<void> {
      this.loading = true
      this.error = null
      try {
        await axios.post('/api/auth/register', payload)
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Registration failed. Please try again.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Fetch current user ────────────────────────────────────────────────────
    async fetchMe(): Promise<void> {
      if (!this.token) return
      this._syncHeader()
      try {
        const { data } = await axios.get('/api/auth/me')
        this.user = data
      } catch {
        // token expired or invalid — clear everything
        this.logout()
      }
    },

    // ── Logout ────────────────────────────────────────────────────────────────
    logout() {
      this.user = null
      this.token = null
      this.error = null
      this._syncHeader()
    },

    // ── Restore session on app start ──────────────────────────────────────────
    init() {
      if (this.token) {
        this._syncHeader()
      }
    },
  },
})
