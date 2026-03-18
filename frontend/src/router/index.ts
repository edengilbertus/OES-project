import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import LoginView from '../views/auth/LoginView.vue'

const routes: RouteRecordRaw[] = [
  // ── Public ──────────────────────────────────────────────────────────────────
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { requiresAuth: false, guestOnly: true },
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('../views/auth/RegisterView.vue'),
    meta: { requiresAuth: false, guestOnly: true },
  },

  // ── Root redirect ────────────────────────────────────────────────────────────
  {
    path: '/',
    redirect: '/dashboard',
  },

  // ── Student routes ───────────────────────────────────────────────────────────
  {
    path: '/dashboard',
    name: 'student-dashboard',
    component: () => import('../views/student/DashboardView.vue'),
    meta: { requiresAuth: true, roles: ['student'] },
  },
  {
    path: '/exams',
    name: 'student-exams',
    component: () => import('../views/student/ExamsView.vue'),
    meta: { requiresAuth: true, roles: ['student'] },
  },
  {
    path: '/exams/:id/take',
    name: 'take-exam',
    component: () => import('../views/student/TakeExamView.vue'),
    meta: { requiresAuth: true, roles: ['student'] },
    props: true,
  },
  {
    path: '/results',
    name: 'student-results',
    component: () => import('../views/student/ResultsView.vue'),
    meta: { requiresAuth: true, roles: ['student'] },
  },

  // ── Lecturer / Admin routes ──────────────────────────────────────────────────
  {
    path: '/lecturer',
    name: 'lecturer-dashboard',
    component: () => import('../views/lecturer/DashboardView.vue'),
    meta: { requiresAuth: true, roles: ['lecturer', 'admin'] },
  },
  {
    path: '/lecturer/exams/create',
    name: 'create-exam',
    component: () => import('../views/lecturer/CreateExamView.vue'),
    meta: { requiresAuth: true, roles: ['lecturer', 'admin'] },
  },
  {
    path: '/lecturer/exams/:id/edit',
    name: 'edit-exam',
    component: () => import('../views/lecturer/CreateExamView.vue'),
    meta: { requiresAuth: true, roles: ['lecturer', 'admin'] },
    props: true,
  },
  {
    path: '/lecturer/exams/:id/monitor',
    name: 'monitor-exam',
    component: () => import('../views/lecturer/MonitorView.vue'),
    meta: { requiresAuth: true, roles: ['lecturer', 'admin'] },
    props: true,
  },

  // ── 404 catch-all ────────────────────────────────────────────────────────────
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    redirect: '/dashboard',
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior(_to, _from, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0 }
  },
})

// ── Navigation guard ───────────────────────────────────────────────────────────
router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('oes_token')
  const authRaw = localStorage.getItem('oes_auth')

  let role: string | null = null
  if (authRaw) {
    try {
      const parsed = JSON.parse(authRaw)
      role = parsed?.user?.role ?? null
    } catch {
      role = null
    }
  }

  const isLoggedIn = !!token && !!role
  const requiresAuth = to.meta.requiresAuth !== false
  const guestOnly = to.meta.guestOnly === true
  const allowedRoles = to.meta.roles as string[] | undefined

  // 1. Route requires auth but user is not logged in → go to login
  if (requiresAuth && !isLoggedIn) {
    return next({ name: 'login', query: { redirect: to.fullPath } })
  }

  // 2. Guest-only route (login/register) but user is already logged in → redirect by role
  if (guestOnly && isLoggedIn) {
    return next(getRoleRedirect(role))
  }

  // 3. Logged-in user accessing a route restricted to certain roles
  if (isLoggedIn && allowedRoles && !allowedRoles.includes(role!)) {
    return next(getRoleRedirect(role))
  }

  next()
})

function getRoleRedirect(role: string | null): string {
  if (role === 'lecturer' || role === 'admin') return '/lecturer'
  return '/dashboard'
}

export default router
