<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import { useExamStore } from '@/stores/exam'
import type { ExamResult } from '@/stores/exam'

const router = useRouter()
const examStore = useExamStore()

onMounted(async () => {
  await examStore.fetchResults()
})

// ── Grade helpers ──────────────────────────────────────────────────────────────
function getGrade(score: number): string {
  if (score >= 80) return 'A'
  if (score >= 70) return 'B'
  if (score >= 60) return 'C'
  if (score >= 50) return 'D'
  return 'F'
}

function getGradeLabel(score: number): string {
  if (score >= 80) return 'Distinction'
  if (score >= 70) return 'Credit'
  if (score >= 60) return 'Pass'
  if (score >= 50) return 'Pass'
  return 'Fail'
}

function getGradeColor(score: number): string {
  if (score >= 80) return '#16a34a'
  if (score >= 70) return '#2563eb'
  if (score >= 60) return '#d97706'
  if (score >= 50) return '#f59e0b'
  return '#dc2626'
}

function getGradeBg(score: number): string {
  if (score >= 80) return '#f0fdf4'
  if (score >= 70) return '#eff6ff'
  if (score >= 60) return '#fffbeb'
  if (score >= 50) return '#fff7ed'
  return '#fef2f2'
}

function getGradeBorder(score: number): string {
  if (score >= 80) return '#bbf7d0'
  if (score >= 70) return '#bfdbfe'
  if (score >= 60) return '#fde68a'
  if (score >= 50) return '#fed7aa'
  return '#fecaca'
}

// ── Summary stats ──────────────────────────────────────────────────────────────
const totalExams = computed(() => examStore.results.length)

const avgScore = computed(() => {
  if (!examStore.results.length) return 0
  const sum = examStore.results.reduce((acc, r) => acc + (r.score ?? 0), 0)
  return Math.round(sum / examStore.results.length)
})

const bestScore = computed(() => {
  if (!examStore.results.length) return 0
  return Math.max(...examStore.results.map((r) => r.score ?? 0))
})

const passCount = computed(() => examStore.results.filter((r) => (r.score ?? 0) >= 50).length)

// ── Formatting ─────────────────────────────────────────────────────────────────
function formatDate(dt: string | null): string {
  if (!dt) return '—'
  return new Date(dt).toLocaleDateString('en-GB', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function formatDuration(minutes: number): string {
  if (minutes < 60) return `${minutes}m`
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return m > 0 ? `${h}h ${m}m` : `${h}h`
}

function goBack() {
  router.push('/dashboard')
}
</script>

<template>
  <AppLayout>
    <div class="results-page">
      <!-- ── Page header ──────────────────────────────────────────────────── -->
      <div class="page-header">
        <div class="header-left">
          <button class="back-btn" @click="goBack">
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
              <polyline points="15 18 9 12 15 6" />
            </svg>
            Back
          </button>
          <div>
            <h1 class="page-title">My Results</h1>
            <p class="page-subtitle">Your complete examination history and performance overview</p>
          </div>
        </div>
      </div>

      <!-- ── Loading ────────────────────────────────────────────────────────── -->
      <div v-if="examStore.loading" class="loading-wrap">
        <div class="spinner-lg" />
        <p class="loading-text">Loading your results…</p>
      </div>

      <template v-else>
        <!-- ── Summary stat cards ──────────────────────────────────────────── -->
        <div class="summary-grid">
          <!-- Total Exams -->
          <div class="summary-card">
            <div class="summary-icon blue">
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              >
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                <polyline points="14 2 14 8 20 8" />
                <line x1="16" y1="13" x2="8" y2="13" />
                <line x1="16" y1="17" x2="8" y2="17" />
              </svg>
            </div>
            <div class="summary-info">
              <span class="summary-value">{{ totalExams }}</span>
              <span class="summary-label">Exams Taken</span>
            </div>
          </div>

          <!-- Average Score -->
          <div class="summary-card">
            <div class="summary-icon purple">
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              >
                <line x1="18" y1="20" x2="18" y2="10" />
                <line x1="12" y1="20" x2="12" y2="4" />
                <line x1="6" y1="20" x2="6" y2="14" />
              </svg>
            </div>
            <div class="summary-info">
              <span class="summary-value">{{ avgScore }}%</span>
              <span class="summary-label">Average Score</span>
            </div>
          </div>

          <!-- Best Score -->
          <div class="summary-card">
            <div class="summary-icon gold">
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              >
                <polygon
                  points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"
                />
              </svg>
            </div>
            <div class="summary-info">
              <span class="summary-value">{{ bestScore }}%</span>
              <span class="summary-label">Best Score</span>
            </div>
          </div>

          <!-- Pass Rate -->
          <div class="summary-card">
            <div class="summary-icon green">
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              >
                <polyline points="20 6 9 17 4 12" />
              </svg>
            </div>
            <div class="summary-info">
              <span class="summary-value">
                {{ totalExams > 0 ? Math.round((passCount / totalExams) * 100) : 0 }}%
              </span>
              <span class="summary-label">Pass Rate</span>
            </div>
          </div>
        </div>

        <!-- ── Empty state ─────────────────────────────────────────────────── -->
        <div v-if="examStore.results.length === 0" class="empty-state">
          <div class="empty-illustration">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="72"
              height="72"
              viewBox="0 0 24 24"
              fill="none"
              stroke="#d1d5db"
              stroke-width="1"
              stroke-linecap="round"
              stroke-linejoin="round"
            >
              <line x1="18" y1="20" x2="18" y2="10" />
              <line x1="12" y1="20" x2="12" y2="4" />
              <line x1="6" y1="20" x2="6" y2="14" />
            </svg>
          </div>
          <h3 class="empty-title">No Results Yet</h3>
          <p class="empty-sub">
            You haven't completed any exams yet. Your results will appear here once you
            submit an exam.
          </p>
          <button class="btn-primary" @click="router.push('/exams')">Browse Available Exams</button>
        </div>

        <!-- ── Results list ────────────────────────────────────────────────── -->
        <div v-else class="results-content">
          <!-- Score cards (visual) -->
          <div class="score-cards">
            <div
              v-for="result in examStore.results"
              :key="result.id"
              class="score-card"
              :style="{
                borderColor: getGradeBorder(result.score ?? 0),
                background: getGradeBg(result.score ?? 0),
              }"
            >
              <!-- Grade circle -->
              <div
                class="grade-circle"
                :style="{
                  background: getGradeColor(result.score ?? 0),
                  boxShadow: `0 4px 16px ${getGradeColor(result.score ?? 0)}40`,
                }"
              >
                <span class="grade-letter">{{ getGrade(result.score ?? 0) }}</span>
              </div>

              <!-- Info -->
              <div class="score-card-info">
                <div class="score-card-top">
                  <span
                    class="course-tag"
                    :style="{
                      background: getGradeColor(result.score ?? 0) + '18',
                      color: getGradeColor(result.score ?? 0),
                    }"
                  >
                    {{ result.course_code || 'EXAM' }}
                  </span>
                  <span
                    class="grade-label-badge"
                    :style="{
                      background: getGradeColor(result.score ?? 0) + '18',
                      color: getGradeColor(result.score ?? 0),
                    }"
                  >
                    {{ getGradeLabel(result.score ?? 0) }}
                  </span>
                </div>
                <h4 class="score-card-title">{{ result.title }}</h4>
                <div class="score-bar-row">
                  <div class="score-bar-track">
                    <div
                      class="score-bar-fill"
                      :style="{
                        width: `${result.score ?? 0}%`,
                        background: getGradeColor(result.score ?? 0),
                      }"
                    />
                  </div>
                  <span
                    class="score-pct"
                    :style="{ color: getGradeColor(result.score ?? 0) }"
                  >
                    {{ result.score?.toFixed(1) ?? '0.0' }}%
                  </span>
                </div>
                <div class="score-meta">
                  <span class="meta-chip">
                    <svg
                      xmlns="http://www.w3.org/2000/svg"
                      width="12"
                      height="12"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    >
                      <circle cx="12" cy="12" r="10" />
                      <polyline points="12 6 12 12 16 14" />
                    </svg>
                    {{ formatDuration(result.duration_minutes) }}
                  </span>
                  <span class="meta-chip">
                    <svg
                      xmlns="http://www.w3.org/2000/svg"
                      width="12"
                      height="12"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      stroke-width="2"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    >
                      <rect x="3" y="4" width="18" height="18" rx="2" ry="2" />
                      <line x1="16" y1="2" x2="16" y2="6" />
                      <line x1="8" y1="2" x2="8" y2="6" />
                      <line x1="3" y1="10" x2="21" y2="10" />
                    </svg>
                    {{ formatDate(result.submitted_at) }}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <!-- History table -->
          <div class="history-section">
            <h3 class="history-title">Exam History</h3>
            <div class="table-wrap">
              <table class="history-table">
                <thead>
                  <tr>
                    <th>Exam</th>
                    <th>Course</th>
                    <th>Duration</th>
                    <th>Submitted</th>
                    <th>Score</th>
                    <th>Grade</th>
                    <th>Result</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="result in examStore.results" :key="result.id">
                    <td class="td-title">{{ result.title }}</td>
                    <td>
                      <span class="table-course-tag">{{ result.course_code || '—' }}</span>
                    </td>
                    <td class="td-center">{{ formatDuration(result.duration_minutes) }}</td>
                    <td class="td-date">{{ formatDate(result.submitted_at) }}</td>
                    <td class="td-center">
                      <span
                        class="table-score"
                        :style="{ color: getGradeColor(result.score ?? 0) }"
                      >
                        {{ result.score?.toFixed(1) ?? '0.0' }}%
                      </span>
                    </td>
                    <td class="td-center">
                      <span
                        class="table-grade"
                        :style="{
                          background: getGradeColor(result.score ?? 0) + '18',
                          color: getGradeColor(result.score ?? 0),
                          border: `1px solid ${getGradeColor(result.score ?? 0)}30`,
                        }"
                      >
                        {{ getGrade(result.score ?? 0) }}
                      </span>
                    </td>
                    <td class="td-center">
                      <span
                        class="table-result-badge"
                        :class="(result.score ?? 0) >= 50 ? 'pass' : 'fail'"
                      >
                        {{ (result.score ?? 0) >= 50 ? 'Pass' : 'Fail' }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </template>
    </div>
  </AppLayout>
</template>

<style scoped>
/* ── Page ───────────────────────────────────────────────────────────────────── */
.results-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
  max-width: 960px;
}

/* ── Page header ────────────────────────────────────────────────────────────── */
.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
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
  padding: 7px 12px;
  cursor: pointer;
  transition: background 0.12s, color 0.12s;
  white-space: nowrap;
  margin-top: 4px;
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
  font-size: 13.5px;
  color: #6b7280;
  margin: 0;
}

/* ── Loading ────────────────────────────────────────────────────────────────── */
.loading-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 0;
  gap: 16px;
}

.spinner-lg {
  width: 36px;
  height: 36px;
  border: 3px solid #e8f0fe;
  border-top-color: #1565c0;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-text {
  font-size: 14px;
  color: #9ca3af;
}

/* ── Summary grid ───────────────────────────────────────────────────────────── */
.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
}

.summary-card {
  background: #ffffff;
  border-radius: 12px;
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  border: 1px solid #eee;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
  transition: box-shadow 0.15s;
}

.summary-card:hover {
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.08);
}

.summary-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.summary-icon.blue   { background: #e8f0fe; color: #1565c0; }
.summary-icon.purple { background: #f5f3ff; color: #7c3aed; }
.summary-icon.gold   { background: #fffbeb; color: #d97706; }
.summary-icon.green  { background: #f0fdf4; color: #16a34a; }

.summary-info {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.summary-value {
  font-size: 26px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1;
}

.summary-label {
  font-size: 12px;
  color: #6b7280;
}

/* ── Empty state ────────────────────────────────────────────────────────────── */
.empty-state {
  background: #ffffff;
  border-radius: 16px;
  border: 1px solid #eee;
  padding: 64px 40px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.empty-illustration {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100px;
  height: 100px;
  background: #f9fafb;
  border-radius: 50%;
  border: 2px dashed #e5e7eb;
}

.empty-title {
  font-size: 18px;
  font-weight: 700;
  color: #374151;
  margin: 0;
}

.empty-sub {
  font-size: 14px;
  color: #9ca3af;
  line-height: 1.6;
  max-width: 380px;
  margin: 0;
}

.btn-primary {
  background: #1565c0;
  color: #ffffff;
  border: none;
  border-radius: 9px;
  padding: 10px 22px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, box-shadow 0.15s;
  margin-top: 8px;
}

.btn-primary:hover {
  background: #0d47a1;
  box-shadow: 0 4px 14px rgba(21, 101, 192, 0.3);
}

/* ── Results content ────────────────────────────────────────────────────────── */
.results-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* ── Score cards ────────────────────────────────────────────────────────────── */
.score-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: 16px;
}

.score-card {
  background: #ffffff;
  border-radius: 14px;
  border: 1px solid #eee;
  padding: 20px;
  display: flex;
  gap: 18px;
  align-items: flex-start;
  transition: box-shadow 0.15s, transform 0.15s;
}

.score-card:hover {
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
  transform: translateY(-1px);
}

.grade-circle {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.grade-letter {
  font-size: 22px;
  font-weight: 800;
  color: #ffffff;
  letter-spacing: -0.03em;
}

.score-card-info {
  flex: 1;
  min-width: 0;
}

.score-card-top {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.course-tag {
  font-size: 10px;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: 4px;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.grade-label-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 3px 8px;
  border-radius: 20px;
}

.score-card-title {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a2e;
  margin: 0 0 12px;
  line-height: 1.4;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* ── Score bar ──────────────────────────────────────────────────────────────── */
.score-bar-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.score-bar-track {
  flex: 1;
  height: 6px;
  background: #f3f4f6;
  border-radius: 3px;
  overflow: hidden;
}

.score-bar-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

.score-pct {
  font-size: 15px;
  font-weight: 700;
  min-width: 44px;
  text-align: right;
}

/* ── Score meta ─────────────────────────────────────────────────────────────── */
.score-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.meta-chip {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11.5px;
  color: #6b7280;
  background: #f9fafb;
  padding: 3px 8px;
  border-radius: 20px;
  border: 1px solid #e5e7eb;
}

/* ── History section ────────────────────────────────────────────────────────── */
.history-section {
  background: #ffffff;
  border-radius: 14px;
  border: 1px solid #eee;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.history-title {
  font-size: 16px;
  font-weight: 700;
  color: #1565c0;
  margin: 0;
  padding: 20px 24px 0;
}

.table-wrap {
  overflow-x: auto;
  padding: 16px 0 0;
}

.history-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13.5px;
}

.history-table thead tr {
  background: #f8fafc;
  border-bottom: 1px solid #e5e7eb;
}

.history-table th {
  padding: 10px 20px;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #9ca3af;
  text-align: left;
  white-space: nowrap;
}

.history-table td {
  padding: 14px 20px;
  border-bottom: 1px solid #f3f4f6;
  color: #374151;
  vertical-align: middle;
}

.history-table tbody tr:last-child td {
  border-bottom: none;
}

.history-table tbody tr:hover td {
  background: #fafbff;
}

.td-title {
  font-weight: 500;
  max-width: 240px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.td-center {
  text-align: center;
}

.td-date {
  white-space: nowrap;
  font-size: 12.5px;
  color: #6b7280;
}

.table-course-tag {
  font-size: 11px;
  font-weight: 700;
  background: #e8f0fe;
  color: #1565c0;
  padding: 3px 8px;
  border-radius: 4px;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  white-space: nowrap;
}

.table-score {
  font-weight: 700;
  font-size: 14px;
}

.table-grade {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 800;
}

.table-result-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.table-result-badge.pass {
  background: #f0fdf4;
  color: #16a34a;
  border: 1px solid #bbf7d0;
}

.table-result-badge.fail {
  background: #fef2f2;
  color: #dc2626;
  border: 1px solid #fecaca;
}

/* ── Responsive ─────────────────────────────────────────────────────────────── */
@media (max-width: 900px) {
  .summary-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .summary-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .score-cards {
    grid-template-columns: 1fr;
  }

  .page-title {
    font-size: 18px;
  }

  .history-table th:nth-child(3),
  .history-table td:nth-child(3),
  .history-table th:nth-child(4),
  .history-table td:nth-child(4) {
    display: none;
  }
}
</style>
