<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import { useExamStore } from '@/stores/exam'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const examStore = useExamStore()
const examId = Number(route.params.id)

// ── Types ──────────────────────────────────────────────────────────────────────
interface ProctorSummary {
  student_id: number
  name: string
  reg_number: string
  total_checks: number
  flag_count: number
  last_seen: string | null
  best_distance: number | null
}

interface ProctorLog {
  id: number
  student_id: number
  name: string
  reg_number: string
  timestamp: string
  verified: number
  distance: number | null
  flag_reason: string | null
}

interface ExamResult {
  student_id: number
  name: string
  reg_number: string
  email: string
  score: number
  submitted_at: string
  flag_count: number
}

// ── State ──────────────────────────────────────────────────────────────────────
const loading        = ref(true)
const error          = ref<string | null>(null)
const summary        = ref<ProctorSummary[]>([])
const logs           = ref<ProctorLog[]>([])
const results        = ref<ExamResult[]>([])
const activeTab      = ref<'summary' | 'logs' | 'results'>('summary')
const searchQuery    = ref('')
const autoRefresh    = ref(false)
let   refreshTimer: ReturnType<typeof setInterval> | null = null

// ── Load data ──────────────────────────────────────────────────────────────────
async function loadAll() {
  try {
    const [summaryRes, logsRes, resultsRes, examRes] = await Promise.allSettled([
      axios.get(`/api/proctor/summary/${examId}`),
      axios.get(`/api/proctor/logs/${examId}`),
      axios.get(`/api/exams/${examId}/results`),
      examStore.fetchExam(examId),
    ])

    if (summaryRes.status === 'fulfilled') summary.value  = summaryRes.value.data
    if (logsRes.status    === 'fulfilled') logs.value     = logsRes.value.data
    if (resultsRes.status === 'fulfilled') results.value  = resultsRes.value.data
  } catch (err: any) {
    error.value = err.response?.data?.error ?? 'Failed to load monitoring data.'
  } finally {
    loading.value = false
  }
}

async function refresh() {
  try {
    const [summaryRes, logsRes] = await Promise.allSettled([
      axios.get(`/api/proctor/summary/${examId}`),
      axios.get(`/api/proctor/logs/${examId}`),
    ])
    if (summaryRes.status === 'fulfilled') summary.value = summaryRes.value.data
    if (logsRes.status    === 'fulfilled') logs.value    = logsRes.value.data
  } catch {/* silent */}
}

function toggleAutoRefresh() {
  autoRefresh.value = !autoRefresh.value
  if (autoRefresh.value) {
    refreshTimer = setInterval(refresh, 15_000)
  } else {
    if (refreshTimer) { clearInterval(refreshTimer); refreshTimer = null }
  }
}

onMounted(() => { loadAll() })
onBeforeUnmount(() => { if (refreshTimer) clearInterval(refreshTimer) })

// ── Computed / filters ─────────────────────────────────────────────────────────
const filteredSummary = computed(() => {
  if (!searchQuery.value.trim()) return summary.value
  const q = searchQuery.value.toLowerCase()
  return summary.value.filter(
    (s) =>
      s.name.toLowerCase().includes(q) ||
      (s.reg_number ?? '').toLowerCase().includes(q),
  )
})

const filteredLogs = computed(() => {
  if (!searchQuery.value.trim()) return logs.value
  const q = searchQuery.value.toLowerCase()
  return logs.value.filter(
    (l) =>
      l.name.toLowerCase().includes(q) ||
      (l.reg_number ?? '').toLowerCase().includes(q),
  )
})

const filteredResults = computed(() => {
  if (!searchQuery.value.trim()) return results.value
  const q = searchQuery.value.toLowerCase()
  return results.value.filter(
    (r) =>
      r.name.toLowerCase().includes(q) ||
      (r.reg_number ?? '').toLowerCase().includes(q) ||
      (r.email ?? '').toLowerCase().includes(q),
  )
})

// ── Stats ──────────────────────────────────────────────────────────────────────
const totalStudentsMonitored = computed(() => summary.value.length)
const totalFlags             = computed(() => summary.value.reduce((s, r) => s + r.flag_count, 0))
const totalSubmissions       = computed(() => results.value.length)
const avgScore               = computed(() => {
  if (!results.value.length) return 0
  return Math.round(results.value.reduce((s, r) => s + (r.score ?? 0), 0) / results.value.length)
})

const flaggedStudents = computed(() => summary.value.filter((s) => s.flag_count > 0).length)

// ── Helpers ────────────────────────────────────────────────────────────────────
function riskLevel(flags: number): 'low' | 'medium' | 'high' {
  if (flags === 0)  return 'low'
  if (flags <= 2)   return 'medium'
  return 'high'
}

function riskColor(flags: number): string {
  if (flags === 0)  return '#22c55e'
  if (flags <= 2)   return '#f59e0b'
  return '#dc2626'
}

function riskBg(flags: number): string {
  if (flags === 0)  return '#f0fdf4'
  if (flags <= 2)   return '#fffbeb'
  return '#fef2f2'
}

function scoreColor(score: number): string {
  if (score >= 70) return '#16a34a'
  if (score >= 50) return '#d97706'
  return '#dc2626'
}

function scoreBg(score: number): string {
  if (score >= 70) return '#f0fdf4'
  if (score >= 50) return '#fffbeb'
  return '#fef2f2'
}

function formatTime(ts: string | null): string {
  if (!ts) return '—'
  return new Date(ts).toLocaleString('en-GB', {
    day:    '2-digit',
    month:  'short',
    hour:   '2-digit',
    minute: '2-digit',
    second: '2-digit',
  })
}

function formatDistance(d: number | null): string {
  if (d === null || d === undefined) return '—'
  return d.toFixed(3)
}

function getGrade(score: number): string {
  if (score >= 80) return 'A'
  if (score >= 70) return 'B'
  if (score >= 60) return 'C'
  if (score >= 50) return 'D'
  return 'F'
}

function flagReasonLabel(reason: string | null): string {
  if (!reason) return ''
  if (reason === 'face_mismatch')    return 'Face Mismatch'
  if (reason === 'no_face_detected') return 'No Face'
  return reason.replace(/_/g, ' ')
}

const AVATAR_COLORS = [
  '#1565c0', '#7c3aed', '#0f766e', '#b45309',
  '#be185d', '#1d4ed8', '#15803d', '#9f1239',
]

function avatarColor(name: string): string {
  let hash = 0
  for (let i = 0; i < name.length; i++) {
    hash = name.charCodeAt(i) + ((hash << 5) - hash)
  }
  return AVATAR_COLORS[Math.abs(hash) % AVATAR_COLORS.length] ?? AVATAR_COLORS[0]!
}
</script>

<template>
  <AppLayout>
    <div class="monitor-page">

      <!-- ── Page header ──────────────────────────────────────────────────── -->
      <div class="page-header">
        <div class="header-left">
          <button class="back-btn" @click="router.push('/lecturer')">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="15 18 9 12 15 6"/>
            </svg>
            Dashboard
          </button>
          <div>
            <h1 class="page-title">Exam Monitor</h1>
            <p class="page-subtitle" v-if="examStore.currentExam">
              {{ examStore.currentExam.course_code && `${examStore.currentExam.course_code} — ` }}{{ examStore.currentExam.title }}
            </p>
          </div>
        </div>

        <div class="header-actions">
          <!-- Auto-refresh toggle -->
          <button
            class="refresh-toggle"
            :class="{ active: autoRefresh }"
            @click="toggleAutoRefresh"
            :title="autoRefresh ? 'Auto-refresh ON (every 15s) — click to stop' : 'Enable auto-refresh'"
          >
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
              :class="{ 'spin-anim': autoRefresh }"
            >
              <polyline points="23 4 23 10 17 10"/>
              <polyline points="1 20 1 14 7 14"/>
              <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>
            </svg>
            {{ autoRefresh ? 'Live' : 'Refresh' }}
          </button>

          <!-- Manual refresh -->
          <button class="icon-btn" @click="refresh" title="Refresh now">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="23 4 23 10 17 10"/>
              <polyline points="1 20 1 14 7 14"/>
              <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>
            </svg>
          </button>
        </div>
      </div>

      <!-- ── Loading ──────────────────────────────────────────────────────── -->
      <div v-if="loading" class="loading-state">
        <div class="spinner-lg" />
        <p>Loading monitoring data…</p>
      </div>

      <!-- ── Error ────────────────────────────────────────────────────────── -->
      <div v-else-if="error" class="error-state">
        <svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 24 24"
          fill="none" stroke="#dc2626" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10"/>
          <line x1="12" y1="8" x2="12" y2="12"/>
          <line x1="12" y1="16" x2="12.01" y2="16"/>
        </svg>
        <p>{{ error }}</p>
        <button class="btn-primary" @click="loadAll">Try Again</button>
      </div>

      <template v-else>
        <!-- ── Stats strip ────────────────────────────────────────────────── -->
        <div class="stats-strip">
          <div class="stat-pill blue">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
              <circle cx="9" cy="7" r="4"/>
              <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
              <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
            </svg>
            <span class="stat-num">{{ totalStudentsMonitored }}</span>
            <span class="stat-name">Students Monitored</span>
          </div>

          <div class="stat-pill" :class="totalFlags > 0 ? 'red' : 'green'">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/>
              <line x1="4" y1="22" x2="4" y2="15"/>
            </svg>
            <span class="stat-num">{{ totalFlags }}</span>
            <span class="stat-name">Total Flags</span>
          </div>

          <div class="stat-pill orange">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="10"/>
              <line x1="12" y1="8" x2="12" y2="12"/>
              <line x1="12" y1="16" x2="12.01" y2="16"/>
            </svg>
            <span class="stat-num">{{ flaggedStudents }}</span>
            <span class="stat-name">Flagged Students</span>
          </div>

          <div class="stat-pill green">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="9 11 12 14 22 4"/>
              <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>
            </svg>
            <span class="stat-num">{{ totalSubmissions }}</span>
            <span class="stat-name">Submitted</span>
          </div>

          <div class="stat-pill purple">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <line x1="18" y1="20" x2="18" y2="10"/>
              <line x1="12" y1="20" x2="12" y2="4"/>
              <line x1="6" y1="20" x2="6" y2="14"/>
            </svg>
            <span class="stat-num">{{ avgScore }}%</span>
            <span class="stat-name">Avg Score</span>
          </div>
        </div>

        <!-- ── Search + Tabs ──────────────────────────────────────────────── -->
        <div class="toolbar">
          <div class="search-wrap">
            <span class="search-icon">
              <svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24"
                fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="11" cy="11" r="8"/>
                <line x1="21" y1="21" x2="16.65" y2="16.65"/>
              </svg>
            </span>
            <input
              v-model="searchQuery"
              type="text"
              class="search-input"
              placeholder="Search by student name or reg number…"
            />
            <button v-if="searchQuery" class="search-clear" @click="searchQuery = ''">
              <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24"
                fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
              </svg>
            </button>
          </div>

          <div class="tabs">
            <button
              class="tab"
              :class="{ active: activeTab === 'summary' }"
              @click="activeTab = 'summary'"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                <circle cx="9" cy="7" r="4"/>
              </svg>
              Student Summary
              <span class="tab-badge">{{ summary.length }}</span>
            </button>
            <button
              class="tab"
              :class="{ active: activeTab === 'logs' }"
              @click="activeTab = 'logs'"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/>
                <line x1="4" y1="22" x2="4" y2="15"/>
              </svg>
              Proctor Logs
              <span class="tab-badge" :class="{ red: totalFlags > 0 }">{{ logs.length }}</span>
            </button>
            <button
              class="tab"
              :class="{ active: activeTab === 'results' }"
              @click="activeTab = 'results'"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <line x1="18" y1="20" x2="18" y2="10"/>
                <line x1="12" y1="20" x2="12" y2="4"/>
                <line x1="6" y1="20" x2="6" y2="14"/>
              </svg>
              Results
              <span class="tab-badge">{{ results.length }}</span>
            </button>
          </div>
        </div>

        <!-- ════════════════════════════════════════════════════════════════ -->
        <!-- TAB 1 — Student Summary                                         -->
        <!-- ════════════════════════════════════════════════════════════════ -->
        <div v-if="activeTab === 'summary'" class="panel">

          <div v-if="filteredSummary.length === 0" class="empty-state">
            <div class="empty-icon">
              <svg xmlns="http://www.w3.org/2000/svg" width="56" height="56" viewBox="0 0 24 24"
                fill="none" stroke="#d1d5db" stroke-width="1" stroke-linecap="round" stroke-linejoin="round">
                <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                <circle cx="9" cy="7" r="4"/>
                <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
                <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
              </svg>
            </div>
            <p class="empty-title">
              {{ searchQuery ? 'No students match your search' : 'No proctoring data yet' }}
            </p>
            <p class="empty-sub">
              {{ searchQuery
                ? 'Try a different name or registration number.'
                : 'Proctoring data will appear here once students start the exam and the camera captures frames.' }}
            </p>
          </div>

          <div v-else class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Student</th>
                  <th class="tc">Checks</th>
                  <th class="tc">Flags</th>
                  <th class="tc">Risk Level</th>
                  <th class="tc">Best Match</th>
                  <th>Last Seen</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="s in filteredSummary"
                  :key="s.student_id"
                  :class="{ 'row-flagged': s.flag_count > 2 }"
                >
                  <!-- Student identity -->
                  <td class="td-student">
                    <div class="student-avatar" :style="{ background: avatarColor(s.name) }">
                      {{ s.name.charAt(0).toUpperCase() }}
                    </div>
                    <div>
                      <div class="student-name">{{ s.name }}</div>
                      <div class="student-reg">{{ s.reg_number || '—' }}</div>
                    </div>
                  </td>

                  <!-- Total checks -->
                  <td class="tc">
                    <span class="chip grey">{{ s.total_checks }}</span>
                  </td>

                  <!-- Flag count -->
                  <td class="tc">
                    <div class="flag-cell">
                      <span
                        class="flag-badge"
                        :style="{
                          background: riskBg(s.flag_count),
                          color: riskColor(s.flag_count),
                          border: `1px solid ${riskColor(s.flag_count)}30`,
                        }"
                      >
                        <svg
                          v-if="s.flag_count > 0"
                          xmlns="http://www.w3.org/2000/svg"
                          width="11"
                          height="11"
                          viewBox="0 0 24 24"
                          fill="currentColor"
                          stroke="none"
                        >
                          <path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/>
                        </svg>
                        {{ s.flag_count }}
                      </span>
                    </div>
                  </td>

                  <!-- Risk level -->
                  <td class="tc">
                    <span
                      class="risk-badge"
                      :class="riskLevel(s.flag_count)"
                    >
                      {{ riskLevel(s.flag_count).toUpperCase() }}
                    </span>
                  </td>

                  <!-- Best distance (lower = better match) -->
                  <td class="tc">
                    <span
                      class="distance-chip"
                      :class="{
                        'dist-good': s.best_distance !== null && s.best_distance < 0.3,
                        'dist-ok':   s.best_distance !== null && s.best_distance >= 0.3 && s.best_distance < 0.45,
                        'dist-bad':  s.best_distance === null || s.best_distance >= 0.45,
                      }"
                    >
                      {{ formatDistance(s.best_distance) }}
                    </span>
                  </td>

                  <!-- Last seen -->
                  <td class="td-date">{{ formatTime(s.last_seen) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- ════════════════════════════════════════════════════════════════ -->
        <!-- TAB 2 — Proctor Logs                                            -->
        <!-- ════════════════════════════════════════════════════════════════ -->
        <div v-if="activeTab === 'logs'" class="panel">

          <div v-if="filteredLogs.length === 0" class="empty-state">
            <div class="empty-icon">
              <svg xmlns="http://www.w3.org/2000/svg" width="56" height="56" viewBox="0 0 24 24"
                fill="none" stroke="#d1d5db" stroke-width="1" stroke-linecap="round" stroke-linejoin="round">
                <path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/>
                <line x1="4" y1="22" x2="4" y2="15"/>
              </svg>
            </div>
            <p class="empty-title">
              {{ searchQuery ? 'No logs match your search' : 'No proctoring logs yet' }}
            </p>
            <p class="empty-sub">Logs appear as students' faces are checked during the exam.</p>
          </div>

          <div v-else class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Student</th>
                  <th class="tc">Status</th>
                  <th class="tc">Distance</th>
                  <th>Flag Reason</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="log in filteredLogs"
                  :key="log.id"
                  :class="{ 'row-flagged': !log.verified }"
                >
                  <!-- Timestamp -->
                  <td class="td-date td-mono">{{ formatTime(log.timestamp) }}</td>

                  <!-- Student -->
                  <td class="td-student compact">
                    <div class="student-avatar sm" :style="{ background: avatarColor(log.name) }">
                      {{ log.name.charAt(0).toUpperCase() }}
                    </div>
                    <div>
                      <div class="student-name sm">{{ log.name }}</div>
                      <div class="student-reg">{{ log.reg_number || '—' }}</div>
                    </div>
                  </td>

                  <!-- Verified -->
                  <td class="tc">
                    <span v-if="log.verified" class="status-chip verified">
                      <svg xmlns="http://www.w3.org/2000/svg" width="11" height="11" viewBox="0 0 24 24"
                        fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                        <polyline points="20 6 9 17 4 12"/>
                      </svg>
                      Verified
                    </span>
                    <span v-else class="status-chip flagged">
                      <svg xmlns="http://www.w3.org/2000/svg" width="11" height="11" viewBox="0 0 24 24"
                        fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="18" y1="6" x2="6" y2="18"/>
                        <line x1="6" y1="6" x2="18" y2="18"/>
                      </svg>
                      Flagged
                    </span>
                  </td>

                  <!-- Distance -->
                  <td class="tc">
                    <span
                      v-if="log.distance !== null"
                      class="distance-chip"
                      :class="{
                        'dist-good': log.distance < 0.3,
                        'dist-ok':   log.distance >= 0.3 && log.distance < 0.45,
                        'dist-bad':  log.distance >= 0.45,
                      }"
                    >
                      {{ formatDistance(log.distance) }}
                    </span>
                    <span v-else class="chip grey">—</span>
                  </td>

                  <!-- Flag reason -->
                  <td>
                    <span
                      v-if="log.flag_reason"
                      class="reason-badge"
                    >
                      {{ flagReasonLabel(log.flag_reason) }}
                    </span>
                    <span v-else class="td-none">—</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- ════════════════════════════════════════════════════════════════ -->
        <!-- TAB 3 — Results                                                 -->
        <!-- ════════════════════════════════════════════════════════════════ -->
        <div v-if="activeTab === 'results'" class="panel">

          <div v-if="filteredResults.length === 0" class="empty-state">
            <div class="empty-icon">
              <svg xmlns="http://www.w3.org/2000/svg" width="56" height="56" viewBox="0 0 24 24"
                fill="none" stroke="#d1d5db" stroke-width="1" stroke-linecap="round" stroke-linejoin="round">
                <line x1="18" y1="20" x2="18" y2="10"/>
                <line x1="12" y1="20" x2="12" y2="4"/>
                <line x1="6" y1="20" x2="6" y2="14"/>
              </svg>
            </div>
            <p class="empty-title">
              {{ searchQuery ? 'No results match your search' : 'No submissions yet' }}
            </p>
            <p class="empty-sub">Results appear here once students submit the exam.</p>
          </div>

          <div v-else class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Student</th>
                  <th class="tc">Score</th>
                  <th class="tc">Grade</th>
                  <th class="tc">Result</th>
                  <th class="tc">Flags</th>
                  <th>Submitted</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="r in filteredResults"
                  :key="r.student_id"
                  :class="{ 'row-flagged': r.flag_count > 2 }"
                >
                  <!-- Student -->
                  <td class="td-student compact">
                    <div class="student-avatar sm" :style="{ background: avatarColor(r.name) }">
                      {{ r.name.charAt(0).toUpperCase() }}
                    </div>
                    <div>
                      <div class="student-name sm">{{ r.name }}</div>
                      <div class="student-reg">{{ r.reg_number || r.email || '—' }}</div>
                    </div>
                  </td>

                  <!-- Score -->
                  <td class="tc">
                    <span
                      class="score-badge"
                      :style="{
                        background: scoreBg(r.score ?? 0),
                        color: scoreColor(r.score ?? 0),
                        border: `1px solid ${scoreColor(r.score ?? 0)}30`,
                      }"
                    >
                      {{ (r.score ?? 0).toFixed(1) }}%
                    </span>
                  </td>

                  <!-- Grade -->
                  <td class="tc">
                    <span
                      class="grade-circle-sm"
                      :style="{
                        background: scoreColor(r.score ?? 0),
                        boxShadow: `0 2px 8px ${scoreColor(r.score ?? 0)}40`,
                      }"
                    >
                      {{ getGrade(r.score ?? 0) }}
                    </span>
                  </td>

                  <!-- Pass / Fail -->
                  <td class="tc">
                    <span
                      class="result-pill"
                      :class="(r.score ?? 0) >= 50 ? 'pass' : 'fail'"
                    >
                      {{ (r.score ?? 0) >= 50 ? 'Pass' : 'Fail' }}
                    </span>
                  </td>

                  <!-- Flag count -->
                  <td class="tc">
                    <span
                      class="flag-badge"
                      :style="{
                        background: riskBg(r.flag_count ?? 0),
                        color: riskColor(r.flag_count ?? 0),
                        border: `1px solid ${riskColor(r.flag_count ?? 0)}30`,
                      }"
                    >
                      {{ r.flag_count ?? 0 }}
                    </span>
                  </td>

                  <!-- Submitted at -->
                  <td class="td-date">{{ formatTime(r.submitted_at) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

      </template>
    </div>
  </AppLayout>
</template>

<script>
// avatarColor helper — must be in setup, defined outside computed
</script>

<style scoped>
/* ── Page ───────────────────────────────────────────────────────────────────── */
.monitor-page {
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-width: 1040px;
}

/* ── Page header ────────────────────────────────────────────────────────────── */
.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.header-left {
  display: flex;
  align-items: flex-start;
  gap: 14px;
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #6b7280;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px 13px;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.12s, color 0.12s;
  margin-top: 4px;
  flex-shrink: 0;
}

.back-btn:hover {
  background: #f3f4f6;
  color: #1565c0;
}

.page-title {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 4px;
  letter-spacing: -0.02em;
}

.page-subtitle {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.refresh-toggle {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 8px 14px;
  background: #f3f4f6;
  border: 1.5px solid #e5e7eb;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  color: #6b7280;
  cursor: pointer;
  transition: background 0.15s, color 0.15s, border-color 0.15s;
}

.refresh-toggle.active {
  background: #e8f0fe;
  border-color: #1565c0;
  color: #1565c0;
}

.refresh-toggle:hover {
  background: #e8f0fe;
  color: #1565c0;
  border-color: #93b4f5;
}

.icon-btn {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #ffffff;
  border: 1.5px solid #e5e7eb;
  border-radius: 8px;
  color: #6b7280;
  cursor: pointer;
  transition: background 0.12s, color 0.12s;
  padding: 0;
}

.icon-btn:hover {
  background: #f3f4f6;
  color: #1565c0;
}

.spin-anim {
  animation: spin 1.2s linear infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }

/* ── Loading / Error ────────────────────────────────────────────────────────── */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 80px 0;
  color: #9ca3af;
  font-size: 14px;
}

.spinner-lg {
  width: 36px;
  height: 36px;
  border: 3px solid #e8f0fe;
  border-top-color: #1565c0;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
  padding: 60px 0;
  text-align: center;
  color: #dc2626;
  font-size: 14px;
}

.btn-primary {
  padding: 9px 20px;
  background: #1565c0;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s;
}

.btn-primary:hover { background: #0d47a1; }

/* ── Stats strip ────────────────────────────────────────────────────────────── */
.stats-strip {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.stat-pill {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 10px;
  border: 1px solid transparent;
  flex: 1;
  min-width: 130px;
}

.stat-pill.blue   { background: #e8f0fe; color: #1565c0; border-color: #c5d8f8; }
.stat-pill.green  { background: #f0fdf4; color: #16a34a; border-color: #bbf7d0; }
.stat-pill.red    { background: #fef2f2; color: #dc2626; border-color: #fecaca; }
.stat-pill.orange { background: #fff7ed; color: #ea580c; border-color: #fed7aa; }
.stat-pill.purple { background: #f5f3ff; color: #7c3aed; border-color: #ddd6fe; }

.stat-num {
  font-size: 20px;
  font-weight: 800;
  line-height: 1;
}

.stat-name {
  font-size: 12px;
  font-weight: 500;
  opacity: 0.85;
}

/* ── Toolbar ────────────────────────────────────────────────────────────────── */
.toolbar {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}

.search-wrap {
  position: relative;
  flex: 1;
  min-width: 220px;
  max-width: 380px;
}

.search-icon {
  position: absolute;
  left: 11px;
  top: 50%;
  transform: translateY(-50%);
  color: #9ca3af;
  pointer-events: none;
  display: flex;
  align-items: center;
}

.search-input {
  width: 100%;
  height: 38px;
  padding: 0 34px 0 36px;
  border: 1.5px solid #e5e7eb;
  border-radius: 9px;
  font-size: 13.5px;
  color: #1a1a2e;
  background: #ffffff;
  outline: none;
  transition: border-color 0.15s, box-shadow 0.15s;
  box-sizing: border-box;
}

.search-input:focus {
  border-color: #1565c0;
  box-shadow: 0 0 0 3px rgba(21, 101, 192, 0.1);
}

.search-input::placeholder { color: #c4c9d4; }

.search-clear {
  position: absolute;
  right: 9px;
  top: 50%;
  transform: translateY(-50%);
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: #f3f4f6;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  transition: background 0.12s, color 0.12s;
  padding: 0;
}

.search-clear:hover { background: #e5e7eb; color: #374151; }

/* ── Tabs ───────────────────────────────────────────────────────────────────── */
.tabs {
  display: flex;
  gap: 4px;
  background: #f3f4f6;
  padding: 4px;
  border-radius: 10px;
}

.tab {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 7px 14px;
  border-radius: 7px;
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
  white-space: nowrap;
}

.tab:hover { color: #1565c0; background: rgba(255,255,255,0.7); }

.tab.active {
  background: #ffffff;
  color: #1565c0;
  font-weight: 600;
  box-shadow: 0 1px 4px rgba(0,0,0,0.1);
}

.tab-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 20px;
  height: 18px;
  padding: 0 5px;
  border-radius: 9px;
  font-size: 11px;
  font-weight: 700;
  background: #e5e7eb;
  color: #6b7280;
}

.tab.active .tab-badge { background: #e8f0fe; color: #1565c0; }
.tab-badge.red { background: #fef2f2; color: #dc2626; }

/* ── Panel shell ────────────────────────────────────────────────────────────── */
.panel {
  background: #ffffff;
  border-radius: 14px;
  border: 1px solid #e5e7eb;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}

/* ── Empty state ────────────────────────────────────────────────────────────── */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 56px 24px;
  text-align: center;
}

.empty-icon { opacity: 0.6; }

.empty-title {
  font-size: 16px;
  font-weight: 600;
  color: #374151;
  margin: 0;
}

.empty-sub {
  font-size: 13.5px;
  color: #9ca3af;
  line-height: 1.6;
  margin: 0;
  max-width: 380px;
}

/* ── Table ──────────────────────────────────────────────────────────────────── */
.table-wrap { overflow-x: auto; }

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13.5px;
}

.data-table thead tr {
  background: #f8fafc;
  border-bottom: 1px solid #e5e7eb;
}

.data-table th {
  padding: 11px 18px;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: #9ca3af;
  text-align: left;
  white-space: nowrap;
}

.data-table th.tc { text-align: center; }

.data-table td {
  padding: 13px 18px;
  border-bottom: 1px solid #f3f4f6;
  vertical-align: middle;
  color: #374151;
}

.data-table tbody tr:last-child td { border-bottom: none; }
.data-table tbody tr:hover td { background: #fafbff; }

.data-table td.tc { text-align: center; }

.row-flagged td { background: #fff8f8 !important; }
.row-flagged:hover td { background: #fff3f3 !important; }

/* ── Student cell ───────────────────────────────────────────────────────────── */
.td-student {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 200px;
}

.td-student.compact { min-width: 160px; }

.student-avatar {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  font-weight: 700;
  color: #ffffff;
  flex-shrink: 0;
}

.student-avatar.sm {
  width: 30px;
  height: 30px;
  font-size: 12px;
}

.student-name {
  font-weight: 600;
  font-size: 13.5px;
  color: #1a1a2e;
  line-height: 1.3;
}

.student-name.sm { font-size: 13px; }

.student-reg {
  font-size: 11.5px;
  color: #9ca3af;
  margin-top: 2px;
}

/* ── Chips & badges ─────────────────────────────────────────────────────────── */
.chip {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
}

.chip.grey { background: #f3f4f6; color: #374151; }

.flag-cell { display: flex; justify-content: center; }

.flag-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 700;
}

.risk-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.06em;
}

.risk-badge.low    { background: #f0fdf4; color: #16a34a; border: 1px solid #bbf7d0; }
.risk-badge.medium { background: #fffbeb; color: #d97706; border: 1px solid #fde68a; }
.risk-badge.high   { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; }

/* ── Distance chip ──────────────────────────────────────────────────────────── */
.distance-chip {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 700;
  font-family: monospace;
}

.dist-good { background: #f0fdf4; color: #16a34a; }
.dist-ok   { background: #fffbeb; color: #d97706; }
.dist-bad  { background: #fef2f2; color: #dc2626; }

/* ── Status chips ───────────────────────────────────────────────────────────── */
.status-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 11.5px;
  font-weight: 600;
}

.status-chip.verified { background: #f0fdf4; color: #16a34a; border: 1px solid #bbf7d0; }
.status-chip.flagged  { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; }

/* ── Score & grade badges ───────────────────────────────────────────────────── */
.score-badge {
  display: inline-block;
  padding: 5px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 700;
}

.grade-circle-sm {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  font-size: 13px;
  font-weight: 800;
  color: #ffffff;
}

.result-pill {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.result-pill.pass { background: #f0fdf4; color: #16a34a; border: 1px solid #bbf7d0; }
.result-pill.fail { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; }

/* ── Reason badge ───────────────────────────────────────────────────────────── */
.reason-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 11.5px;
  font-weight: 600;
  background: #fff7ed;
  color: #c2410c;
  border: 1px solid #fed7aa;
}

/* ── Date / mono cells ──────────────────────────────────────────────────────── */
.td-date {
  font-size: 12.5px;
  color: #6b7280;
  white-space: nowrap;
}

.td-mono {
  font-family: monospace;
  font-size: 12px;
}

.td-none { color: #d1d5db; }

/* ── Responsive ─────────────────────────────────────────────────────────────── */
@media (max-width: 900px) {
  .stats-strip { gap: 8px; }
  .stat-pill { min-width: 100px; padding: 8px 12px; }
  .stat-num  { font-size: 18px; }
}

@media (max-width: 640px) {
  .toolbar { flex-direction: column; align-items: stretch; }
  .search-wrap { max-width: 100%; }
  .tabs { overflow-x: auto; }
}
</style>
