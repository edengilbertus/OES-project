<script setup lang="ts">
import { onMounted, computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import { useExamStore, type Exam } from '@/stores/exam'
import { useAuthStore } from '@/stores/auth'
import axios from 'axios'

const router = useRouter()
const examStore = useExamStore()
const auth = useAuthStore()

const statusUpdating = ref<number | null>(null)
const deleteConfirm = ref<number | null>(null)
const statsData = ref({ total_users: 0, total_exams: 0, submitted_sessions: 0, total_flags: 0 })

onMounted(async () => {
  await examStore.fetchExams()
  if (auth.isAdmin) {
    try {
      const { data } = await axios.get('/api/admin/stats')
      statsData.value = data
    } catch {/* ignore */}
  }
})

const totalExams   = computed(() => examStore.exams.length)
const activeExams  = computed(() => examStore.exams.filter(e => e.status === 'active').length)
const draftExams   = computed(() => examStore.exams.filter(e => e.status === 'draft').length)
const closedExams  = computed(() => examStore.exams.filter(e => e.status === 'closed').length)

function statusColor(status: string): string {
  if (status === 'active') return '#22c55e'
  if (status === 'closed') return '#9ca3af'
  return '#f59e0b'
}

function statusBg(status: string): string {
  if (status === 'active') return '#f0fdf4'
  if (status === 'closed') return '#f9fafb'
  return '#fff7ed'
}

function formatDate(dt: string | null): string {
  if (!dt) return '—'
  return new Date(dt).toLocaleDateString('en-GB', {
    day: '2-digit', month: 'short', year: 'numeric',
  })
}

async function changeStatus(exam: Exam, status: 'draft' | 'active' | 'closed'): Promise<void> {
  statusUpdating.value = exam.id
  try {
    await examStore.updateExamStatus(exam.id, status)
  } finally {
    statusUpdating.value = null
  }
}

async function deleteExam(id: number) {
  try {
    await examStore.deleteExam(id)
  } finally {
    deleteConfirm.value = null
  }
}

function goCreate() { router.push('/lecturer/exams/create') }
function goEdit(id: number) { router.push(`/lecturer/exams/${id}/edit`) }
function goMonitor(id: number) { router.push(`/lecturer/exams/${id}/monitor`) }

function firstName(name: string): string {
  return name.trim().split(' ')[0] ?? name
}

function greeting(): string {
  const h = new Date().getHours()
  if (h < 12) return 'Good morning'
  if (h < 17) return 'Good afternoon'
  return 'Good evening'
}
</script>

<template>
  <AppLayout>
    <div class="lecturer-dashboard">

      <!-- ── Greeting banner ──────────────────────────────────────────────── -->
      <div class="banner">
        <div class="banner-content">
          <h2 class="banner-title">
            {{ greeting() }}, {{ firstName(auth.user?.name ?? 'Lecturer') }}
          </h2>
          <p class="banner-sub">
            Manage your examinations, monitor student activity, and review results
            from your lecturer dashboard.
          </p>
        </div>
        <button class="banner-cta" @click="goCreate">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"/>
            <line x1="12" y1="8" x2="12" y2="16"/>
            <line x1="8" y1="12" x2="16" y2="12"/>
          </svg>
          Create New Exam
        </button>
      </div>

      <!-- ── Stats row ────────────────────────────────────────────────────── -->
      <div class="stats-row">
        <div class="stat-card">
          <div class="stat-icon blue">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
              <polyline points="14 2 14 8 20 8"/>
              <line x1="16" y1="13" x2="8" y2="13"/>
              <line x1="16" y1="17" x2="8" y2="17"/>
            </svg>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ totalExams }}</span>
            <span class="stat-label">Total Exams</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon green">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <polygon points="5 3 19 12 5 21 5 3"/>
            </svg>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ activeExams }}</span>
            <span class="stat-label">Active Exams</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon orange">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/>
            </svg>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ draftExams }}</span>
            <span class="stat-label">Drafts</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon grey">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
              <line x1="3" y1="9" x2="21" y2="9"/>
              <line x1="3" y1="15" x2="21" y2="15"/>
              <line x1="9" y1="3" x2="9" y2="21"/>
              <line x1="15" y1="3" x2="15" y2="21"/>
            </svg>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ closedExams }}</span>
            <span class="stat-label">Closed</span>
          </div>
        </div>
      </div>

      <!-- ── Exam management table ─────────────────────────────────────────── -->
      <div class="table-section">
        <div class="section-header">
          <h3 class="section-title">My Exams</h3>
          <button class="create-btn" @click="goCreate">
            <svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <line x1="12" y1="5" x2="12" y2="19"/>
              <line x1="5" y1="12" x2="19" y2="12"/>
            </svg>
            New Exam
          </button>
        </div>

        <!-- Loading -->
        <div v-if="examStore.loading" class="table-loading">
          <div class="spinner" />
          <span>Loading exams…</span>
        </div>

        <!-- Empty -->
        <div v-else-if="examStore.exams.length === 0" class="table-empty">
          <div class="empty-icon">
            <svg xmlns="http://www.w3.org/2000/svg" width="56" height="56" viewBox="0 0 24 24"
              fill="none" stroke="#d1d5db" stroke-width="1" stroke-linecap="round" stroke-linejoin="round">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
              <polyline points="14 2 14 8 20 8"/>
              <line x1="16" y1="13" x2="8" y2="13"/>
              <line x1="16" y1="17" x2="8" y2="17"/>
            </svg>
          </div>
          <p class="empty-title">No exams yet</p>
          <p class="empty-sub">Create your first exam to get started.</p>
          <button class="btn-primary" @click="goCreate">Create Exam</button>
        </div>

        <!-- Table -->
        <div v-else class="table-wrap">
          <table class="exam-table">
            <thead>
              <tr>
                <th>Exam / Course</th>
                <th>Duration</th>
                <th>Start Date</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="exam in examStore.exams" :key="exam.id">
                <!-- Title + course code -->
                <td class="td-title-cell">
                  <div class="exam-name">{{ exam.title }}</div>
                  <div class="exam-course">
                    <span v-if="exam.course_code" class="course-tag">{{ exam.course_code }}</span>
                    <span v-if="exam.description" class="exam-desc-preview">{{ exam.description }}</span>
                  </div>
                </td>

                <!-- Duration -->
                <td class="td-center">
                  <span class="duration-chip">
                    <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24"
                      fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
                    </svg>
                    {{ exam.duration_minutes }} min
                  </span>
                </td>

                <!-- Start date -->
                <td class="td-center td-date">{{ formatDate(exam.start_time) }}</td>

                <!-- Status badge + quick toggle -->
                <td class="td-center">
                  <div class="status-wrap">
                    <span
                      class="status-badge"
                      :style="{
                        background: statusBg(exam.status),
                        color: statusColor(exam.status),
                        border: `1px solid ${statusColor(exam.status)}30`,
                      }"
                    >
                      <span class="status-dot" :style="{ background: statusColor(exam.status) }" />
                      {{ exam.status }}
                    </span>

                    <!-- Status quick actions -->
                    <div class="status-actions" v-if="statusUpdating !== exam.id">
                      <button
                        v-if="exam.status !== 'active'"
                        class="status-btn green-btn"
                        title="Set Active"
                        @click="changeStatus(exam, 'active')"
                      >▶</button>
                      <button
                        v-if="exam.status !== 'draft'"
                        class="status-btn grey-btn"
                        title="Set Draft"
                        @click="changeStatus(exam, 'draft')"
                      >✎</button>
                      <button
                        v-if="exam.status !== 'closed'"
                        class="status-btn red-btn"
                        title="Close Exam"
                        @click="changeStatus(exam, 'closed')"
                      >■</button>
                    </div>
                    <div v-else class="status-spinner" />
                  </div>
                </td>

                <!-- Actions -->
                <td class="td-actions">
                  <!-- Edit -->
                  <button class="action-btn edit-btn" title="Edit exam" @click="goEdit(exam.id)">
                    <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                      fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                      <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                    </svg>
                    Edit
                  </button>

                  <!-- Monitor -->
                  <button
                    class="action-btn monitor-btn"
                    title="Monitor exam"
                    @click="goMonitor(exam.id)"
                  >
                    <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                      fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                      <circle cx="12" cy="12" r="3"/>
                    </svg>
                    Monitor
                  </button>

                  <!-- Delete -->
                  <template v-if="deleteConfirm === exam.id">
                    <button class="action-btn confirm-delete-btn" @click="deleteExam(exam.id)">Confirm</button>
                    <button class="action-btn cancel-btn" @click="deleteConfirm = null">Cancel</button>
                  </template>
                  <button
                    v-else
                    class="action-btn delete-btn"
                    title="Delete exam"
                    @click="deleteConfirm = exam.id"
                  >
                    <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                      fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <polyline points="3 6 5 6 21 6"/>
                      <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
                      <path d="M10 11v6"/><path d="M14 11v6"/>
                      <path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
                    </svg>
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

    </div>
  </AppLayout>
</template>

<style scoped>
/* ── Page ───────────────────────────────────────────────────────────────────── */
.lecturer-dashboard {
  display: flex;
  flex-direction: column;
  gap: 24px;
  max-width: 1000px;
}

/* ── Banner ─────────────────────────────────────────────────────────────────── */
.banner {
  background: linear-gradient(135deg, #1565c0 0%, #1976d2 60%, #2196f3 100%);
  border-radius: 14px;
  padding: 28px 32px;
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  position: relative;
  overflow: hidden;
}

.banner::before {
  content: '';
  position: absolute;
  top: -50px; right: -50px;
  width: 200px; height: 200px;
  border-radius: 50%;
  background: rgba(255,255,255,0.05);
  pointer-events: none;
}

.banner-content { flex: 1; min-width: 0; position: relative; z-index: 1; }

.banner-title {
  font-size: 21px;
  font-weight: 700;
  margin: 0 0 8px;
  line-height: 1.25;
  letter-spacing: -0.01em;
}

.banner-sub {
  font-size: 13.5px;
  opacity: 0.85;
  margin: 0;
  line-height: 1.6;
  max-width: 560px;
}

.banner-cta {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 11px 22px;
  background: #ffffff;
  color: #1565c0;
  border: none;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
  transition: box-shadow 0.15s, transform 0.1s;
  flex-shrink: 0;
  position: relative;
  z-index: 1;
}

.banner-cta:hover {
  box-shadow: 0 6px 20px rgba(0,0,0,0.2);
  transform: translateY(-1px);
}

/* ── Stats row ──────────────────────────────────────────────────────────────── */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
}

.stat-card {
  background: #ffffff;
  border-radius: 12px;
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  border: 1px solid #eee;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  transition: box-shadow 0.15s;
}

.stat-card:hover { box-shadow: 0 4px 14px rgba(0,0,0,0.08); }

.stat-icon {
  width: 46px; height: 46px;
  border-radius: 11px;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}

.stat-icon.blue   { background: #e8f0fe; color: #1565c0; }
.stat-icon.green  { background: #f0fdf4; color: #16a34a; }
.stat-icon.orange { background: #fff7ed; color: #ea580c; }
.stat-icon.grey   { background: #f3f4f6; color: #6b7280; }

.stat-info {
  display: flex; flex-direction: column; gap: 2px;
}

.stat-value {
  font-size: 26px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1;
}

.stat-label {
  font-size: 12px;
  color: #6b7280;
}

/* ── Table section ──────────────────────────────────────────────────────────── */
.table-section {
  background: #ffffff;
  border-radius: 14px;
  border: 1px solid #eee;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px 16px;
  border-bottom: 1px solid #f3f4f6;
}

.section-title {
  font-size: 17px;
  font-weight: 700;
  color: #1565c0;
  margin: 0;
}

.create-btn {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 8px 16px;
  background: #1565c0;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, box-shadow 0.15s;
}

.create-btn:hover {
  background: #0d47a1;
  box-shadow: 0 4px 12px rgba(21,101,192,0.3);
}

/* ── Loading / empty ────────────────────────────────────────────────────────── */
.table-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  padding: 60px 24px;
  color: #9ca3af;
  font-size: 14px;
}

.spinner {
  width: 24px; height: 24px;
  border: 2.5px solid #e8f0fe;
  border-top-color: #1565c0;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  flex-shrink: 0;
}

@keyframes spin { to { transform: rotate(360deg); } }

.status-spinner {
  width: 16px; height: 16px;
  border: 2px solid #e8f0fe;
  border-top-color: #1565c0;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.table-empty {
  padding: 60px 24px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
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
  margin: 0;
}

.btn-primary {
  margin-top: 8px;
  padding: 9px 22px;
  background: #1565c0;
  color: #ffffff;
  border: none;
  border-radius: 9px;
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, box-shadow 0.15s;
}

.btn-primary:hover {
  background: #0d47a1;
  box-shadow: 0 4px 14px rgba(21,101,192,0.3);
}

/* ── Table ──────────────────────────────────────────────────────────────────── */
.table-wrap { overflow-x: auto; }

.exam-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13.5px;
}

.exam-table thead tr {
  background: #f8fafc;
  border-bottom: 1px solid #e5e7eb;
}

.exam-table th {
  padding: 11px 20px;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: #9ca3af;
  text-align: left;
  white-space: nowrap;
}

.exam-table td {
  padding: 14px 20px;
  border-bottom: 1px solid #f3f4f6;
  vertical-align: middle;
}

.exam-table tbody tr:last-child td { border-bottom: none; }

.exam-table tbody tr:hover td { background: #fafbff; }

/* ── Title cell ─────────────────────────────────────────────────────────────── */
.td-title-cell { max-width: 320px; }

.exam-name {
  font-weight: 600;
  color: #1a1a2e;
  font-size: 14px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-bottom: 4px;
}

.exam-course {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.course-tag {
  font-size: 10px;
  font-weight: 700;
  background: #e8f0fe;
  color: #1565c0;
  padding: 2px 7px;
  border-radius: 4px;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  white-space: nowrap;
}

.exam-desc-preview {
  font-size: 12px;
  color: #9ca3af;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 200px;
}

/* ── Center cells ───────────────────────────────────────────────────────────── */
.td-center { text-align: center; }

.td-date {
  font-size: 12.5px;
  color: #6b7280;
  white-space: nowrap;
}

.duration-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 12.5px;
  color: #374151;
  background: #f3f4f6;
  padding: 4px 9px;
  border-radius: 20px;
}

/* ── Status badge ───────────────────────────────────────────────────────────── */
.status-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11.5px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 20px;
  text-transform: capitalize;
  white-space: nowrap;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-actions {
  display: flex;
  gap: 4px;
  opacity: 0;
  transition: opacity 0.15s;
}

tr:hover .status-actions { opacity: 1; }

.status-btn {
  width: 22px;
  height: 22px;
  border-radius: 5px;
  border: none;
  cursor: pointer;
  font-size: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.12s, transform 0.1s;
  font-family: inherit;
}

.status-btn:hover { transform: scale(1.1); }

.green-btn  { background: #dcfce7; color: #16a34a; }
.green-btn:hover  { background: #bbf7d0; }
.grey-btn   { background: #f3f4f6; color: #6b7280; }
.grey-btn:hover   { background: #e5e7eb; }
.red-btn    { background: #fee2e2; color: #dc2626; }
.red-btn:hover    { background: #fecaca; }

/* ── Action buttons ─────────────────────────────────────────────────────────── */
.td-actions {
  white-space: nowrap;
  text-align: right;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 12px;
  border-radius: 7px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  border: none;
  transition: background 0.12s, transform 0.1s;
  margin-left: 4px;
}

.action-btn:hover { transform: translateY(-1px); }

.edit-btn {
  background: #e8f0fe;
  color: #1565c0;
}
.edit-btn:hover { background: #c5d8f8; }

.monitor-btn {
  background: #f0fdf4;
  color: #16a34a;
}
.monitor-btn:hover { background: #dcfce7; }

.delete-btn {
  background: #fef2f2;
  color: #dc2626;
}
.delete-btn:hover { background: #fecaca; }

.confirm-delete-btn {
  background: #dc2626;
  color: #ffffff;
}
.confirm-delete-btn:hover { background: #b91c1c; }

.cancel-btn {
  background: #f3f4f6;
  color: #374151;
}
.cancel-btn:hover { background: #e5e7eb; }

/* ── Responsive ─────────────────────────────────────────────────────────────── */
@media (max-width: 900px) {
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }

  .banner {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }

  .banner-cta {
    align-self: flex-start;
  }
}

@media (max-width: 640px) {
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }

  .exam-table th:nth-child(3),
  .exam-table td:nth-child(3) {
    display: none;
  }
}
