<script setup lang="ts">
import { onMounted, computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import { useExamStore, type Exam } from '@/stores/exam'

const router = useRouter()
const examStore = useExamStore()

const activeTab = ref<'all' | 'active' | 'closed'>('all')
const searchQuery = ref('')

onMounted(async () => {
  await examStore.fetchExams()
})

const filteredExams = computed((): Exam[] => {
  let list = examStore.exams

  if (activeTab.value !== 'all') {
    list = list.filter((e) => e.status === activeTab.value)
  }

  if (searchQuery.value.trim()) {
    const q = searchQuery.value.trim().toLowerCase()
    list = list.filter(
      (e) =>
        e.title.toLowerCase().includes(q) ||
        e.course_code?.toLowerCase().includes(q) ||
        e.description?.toLowerCase().includes(q),
    )
  }

  return list
})

const tabCounts = computed(() => ({
  all: examStore.exams.length,
  active: examStore.exams.filter((e) => e.status === 'active').length,
  closed: examStore.exams.filter((e) => e.status === 'closed').length,
}))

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

function goToExam(exam: Exam) {
  if (exam.status === 'active') {
    router.push(`/exams/${exam.id}/take`)
  }
}
</script>

<template>
  <AppLayout>
    <div class="exams-page">

      <!-- ── Page heading ─────────────────────────────────────────────────── -->
      <div class="page-header">
        <div class="page-title-group">
          <h1 class="page-title">Exams &amp; Assessments</h1>
          <p class="page-sub">View and take your scheduled examinations.</p>
        </div>
      </div>

      <!-- ── Search + Tabs bar ────────────────────────────────────────────── -->
      <div class="toolbar">
        <!-- Search -->
        <div class="search-wrap">
          <span class="search-icon">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
            </svg>
          </span>
          <input
            v-model="searchQuery"
            type="text"
            class="search-input"
            placeholder="Search by title or course code…"
          />
          <button
            v-if="searchQuery"
            class="search-clear"
            @click="searchQuery = ''"
            aria-label="Clear search"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>

        <!-- Tabs -->
        <div class="tabs">
          <button
            v-for="tab in (['all', 'active', 'closed'] as const)"
            :key="tab"
            class="tab"
            :class="{ active: activeTab === tab }"
            @click="activeTab = tab"
          >
            {{ tab === 'all' ? 'All' : tab === 'active' ? 'Active' : 'Closed' }}
            <span class="tab-badge">{{ tabCounts[tab] }}</span>
          </button>
        </div>
      </div>

      <!-- ── Loading ──────────────────────────────────────────────────────── -->
      <div v-if="examStore.loading" class="skeleton-grid">
        <div v-for="i in 6" :key="i" class="skeleton-card" />
      </div>

      <!-- ── Empty state ──────────────────────────────────────────────────── -->
      <div v-else-if="filteredExams.length === 0" class="empty-state">
        <div class="empty-icon">
          <svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24"
            fill="none" stroke="#d1d5db" stroke-width="1" stroke-linecap="round" stroke-linejoin="round">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
            <line x1="16" y1="13" x2="8" y2="13"/>
            <line x1="16" y1="17" x2="8" y2="17"/>
            <polyline points="10 9 9 9 8 9"/>
          </svg>
        </div>
        <p class="empty-title">
          {{ searchQuery ? 'No results found' : 'No exams available' }}
        </p>
        <p class="empty-body">
          {{ searchQuery
            ? `No exams match "${searchQuery}". Try a different search term.`
            : activeTab === 'active'
              ? 'There are no active exams right now. Check back later.'
              : activeTab === 'closed'
                ? 'No closed exams found.'
                : 'No exams have been assigned to you yet.' }}
        </p>
        <button v-if="searchQuery" class="clear-btn" @click="searchQuery = ''">
          Clear search
        </button>
      </div>

      <!-- ── Exam grid ─────────────────────────────────────────────────────── -->
      <div v-else class="exam-grid">
        <div
          v-for="exam in filteredExams"
          :key="exam.id"
          class="exam-card"
          :class="{
            'is-active': exam.status === 'active',
            'is-closed': exam.status === 'closed',
            'is-draft': exam.status === 'draft',
          }"
          @click="goToExam(exam)"
        >
          <!-- Top colour strip -->
          <div class="card-strip" :class="exam.status" />

          <div class="card-inner">
            <!-- Row 1: course code + status badge -->
            <div class="card-row-top">
              <span class="course-pill">{{ exam.course_code || 'EXAM' }}</span>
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
            </div>

            <!-- Title -->
            <h3 class="card-title">{{ exam.title }}</h3>

            <!-- Description -->
            <p v-if="exam.description" class="card-desc">{{ exam.description }}</p>

            <!-- Meta -->
            <div class="card-meta">
              <span class="meta-chip">
                <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24"
                  fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
                </svg>
                {{ exam.duration_minutes }} min
              </span>

              <span v-if="exam.start_time" class="meta-chip">
                <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24"
                  fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3" y="4" width="18" height="18" rx="2" ry="2"/>
                  <line x1="16" y1="2" x2="16" y2="6"/>
                  <line x1="8" y1="2" x2="8" y2="6"/>
                  <line x1="3" y1="10" x2="21" y2="10"/>
                </svg>
                {{ formatDate(exam.start_time) }}
              </span>

              <span v-if="exam.creator_name" class="meta-chip">
                <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24"
                  fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                  <circle cx="12" cy="7" r="4"/>
                </svg>
                {{ exam.creator_name }}
              </span>
            </div>

            <!-- Footer: CTA -->
            <div class="card-footer">
              <button
                v-if="exam.status === 'active'"
                class="btn-take"
                @click.stop="goToExam(exam)"
              >
                <svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24"
                  fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                  <polygon points="5 3 19 12 5 21 5 3"/>
                </svg>
                Start Exam
              </button>

              <button
                v-else-if="exam.status === 'closed'"
                class="btn-results"
                @click.stop="router.push('/results')"
              >
                <svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24"
                  fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <line x1="18" y1="20" x2="18" y2="10"/>
                  <line x1="12" y1="20" x2="12" y2="4"/>
                  <line x1="6" y1="20" x2="6" y2="14"/>
                </svg>
                View Results
              </button>

              <span v-else class="btn-draft">
                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                  fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <circle cx="12" cy="12" r="10"/>
                  <line x1="12" y1="8" x2="12" y2="12"/>
                  <line x1="12" y1="16" x2="12.01" y2="16"/>
                </svg>
                Not available yet
              </span>
            </div>
          </div>
        </div>
      </div>

    </div>
  </AppLayout>
</template>

<style scoped>
.exams-page {
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-width: 1000px;
}

/* ── Page header ────────────────────────────────────────────────────────────── */
.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
}

.page-title {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 4px;
  letter-spacing: -0.02em;
}

.page-sub {
  font-size: 13.5px;
  color: #6b7280;
  margin: 0;
}

/* ── Toolbar ────────────────────────────────────────────────────────────────── */
.toolbar {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

/* ── Search ─────────────────────────────────────────────────────────────────── */
.search-wrap {
  position: relative;
  flex: 1;
  min-width: 220px;
  max-width: 360px;
}

.search-icon {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  color: #9ca3af;
  display: flex;
  align-items: center;
  pointer-events: none;
}

.search-input {
  width: 100%;
  height: 40px;
  padding: 0 36px 0 38px;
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

.search-input::placeholder {
  color: #c4c9d4;
}

.search-clear {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  color: #9ca3af;
  background: #f3f4f6;
  border: none;
  cursor: pointer;
  transition: background 0.12s, color 0.12s;
  padding: 0;
}

.search-clear:hover {
  background: #e5e7eb;
  color: #374151;
}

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
  gap: 7px;
  padding: 7px 16px;
  border-radius: 7px;
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: background 0.15s, color 0.15s, box-shadow 0.15s;
  white-space: nowrap;
}

.tab:hover {
  color: #1565c0;
  background: rgba(255, 255, 255, 0.7);
}

.tab.active {
  background: #ffffff;
  color: #1565c0;
  font-weight: 600;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
}

.tab-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 20px;
  height: 20px;
  padding: 0 6px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 700;
  background: #e5e7eb;
  color: #6b7280;
}

.tab.active .tab-badge {
  background: #e8f0fe;
  color: #1565c0;
}

/* ── Loading skeletons ──────────────────────────────────────────────────────── */
.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

.skeleton-card {
  height: 220px;
  border-radius: 12px;
  background: linear-gradient(90deg, #f0f0f0 25%, #e8e8e8 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
}

@keyframes shimmer {
  0%   { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* ── Empty state ────────────────────────────────────────────────────────────── */
.empty-state {
  background: #ffffff;
  border-radius: 14px;
  border: 1px solid #e5e7eb;
  padding: 56px 24px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.empty-icon {
  margin-bottom: 6px;
  opacity: 0.7;
}

.empty-title {
  font-size: 17px;
  font-weight: 700;
  color: #374151;
  margin: 0;
}

.empty-body {
  font-size: 14px;
  color: #9ca3af;
  line-height: 1.6;
  max-width: 400px;
  margin: 0;
}

.clear-btn {
  margin-top: 8px;
  padding: 9px 20px;
  background: #e8f0fe;
  color: #1565c0;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s;
}

.clear-btn:hover {
  background: #c5d8f8;
}

/* ── Exam grid ──────────────────────────────────────────────────────────────── */
.exam-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

/* ── Exam card ──────────────────────────────────────────────────────────────── */
.exam-card {
  background: #ffffff;
  border-radius: 13px;
  border: 1.5px solid #e5e7eb;
  overflow: hidden;
  transition:
    transform 0.15s,
    box-shadow 0.15s,
    border-color 0.15s;
  display: flex;
  flex-direction: column;
}

.exam-card.is-active {
  cursor: pointer;
}

.exam-card.is-active:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 28px rgba(21, 101, 192, 0.13);
  border-color: #93b4f5;
}

.exam-card.is-closed {
  opacity: 0.85;
}

.exam-card.is-draft {
  opacity: 0.7;
  cursor: default;
}

/* Card top strip */
.card-strip {
  height: 5px;
  flex-shrink: 0;
}

.card-strip.active  { background: linear-gradient(90deg, #1565c0, #42a5f5); }
.card-strip.closed  { background: linear-gradient(90deg, #9ca3af, #d1d5db); }
.card-strip.draft   { background: linear-gradient(90deg, #f59e0b, #fcd34d); }

.card-inner {
  padding: 18px 20px 20px;
  display: flex;
  flex-direction: column;
  flex: 1;
}

/* Row: course code + status */
.card-row-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.course-pill {
  font-size: 11px;
  font-weight: 700;
  background: #e8f0fe;
  color: #1565c0;
  padding: 3px 9px;
  border-radius: 5px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  font-weight: 600;
  padding: 4px 9px;
  border-radius: 20px;
  text-transform: capitalize;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}

/* Title */
.card-title {
  font-size: 15px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 8px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Description */
.card-desc {
  font-size: 13px;
  color: #6b7280;
  line-height: 1.5;
  margin: 0 0 14px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  flex: 1;
}

/* Meta chips */
.card-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 16px;
}

.meta-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: #6b7280;
  background: #f3f4f6;
  padding: 4px 9px;
  border-radius: 6px;
}

/* Footer */
.card-footer {
  margin-top: auto;
}

.btn-take {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  height: 40px;
  background: linear-gradient(135deg, #1565c0, #1976d2);
  color: #ffffff;
  border: none;
  border-radius: 9px;
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, box-shadow 0.15s, transform 0.1s;
  letter-spacing: 0.01em;
}

.btn-take:hover {
  background: linear-gradient(135deg, #0d47a1, #1565c0);
  box-shadow: 0 4px 14px rgba(21, 101, 192, 0.35);
  transform: translateY(-1px);
}

.btn-results {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  height: 40px;
  background: #f3f4f6;
  color: #374151;
  border: 1.5px solid #e5e7eb;
  border-radius: 9px;
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, border-color 0.15s;
}

.btn-results:hover {
  background: #e5e7eb;
  border-color: #d1d5db;
}

.btn-draft {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  width: 100%;
  height: 40px;
  color: #9ca3af;
  font-size: 13px;
  border: 1.5px dashed #e5e7eb;
  border-radius: 9px;
  background: #fafafa;
  cursor: default;
}

/* ── Responsive ─────────────────────────────────────────────────────────────── */
@media (max-width: 640px) {
  .toolbar {
    flex-direction: column;
    align-items: stretch;
  }

  .search-wrap {
    max-width: 100%;
  }

  .tabs {
    justify-content: center;
  }

  .exam-grid {
    grid-template-columns: 1fr;
  }
}
</style>
