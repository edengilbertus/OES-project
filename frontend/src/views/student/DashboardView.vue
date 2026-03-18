<script setup lang="ts">
import { onMounted, computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import { useAuthStore } from '@/stores/auth'
import { useExamStore } from '@/stores/exam'

const auth = useAuthStore()
const examStore = useExamStore()
const router = useRouter()

const bannerSlide = ref(0)
const bannerSlides = [
  {
    title: (name: string) => `Good ${getGreeting()}, ${firstName(name)}`,
    body: 'Your all-in-one platform for managing your studies and staying updated with university announcements. Explore the features and make the most of your learning experience.',
  },
  {
    title: () => 'Exam Proctoring Enabled',
    body: 'All online exams use AI facial recognition to verify your identity. Make sure your face is registered before taking any exam.',
  },
  {
    title: () => 'Academic Integrity',
    body: 'Victoria University is committed to upholding academic standards. Any attempt to cheat will be flagged and reported to the academic office.',
  },
  {
    title: () => 'Need Help?',
    body: 'Contact the examination office at exams@vu.ac.ug or visit the Chats & Inquiries section to raise a support ticket.',
  },
]

function getGreeting(): string {
  const h = new Date().getHours()
  if (h < 12) return 'morning'
  if (h < 17) return 'afternoon'
  return 'evening'
}

function firstName(name: string): string {
  return name.trim().split(' ')[0] ?? name
}

const currentSlide = computed(() => bannerSlides[bannerSlide.value] ?? bannerSlides[0]!)
const currentTitle = computed(() =>
  currentSlide.value.title(auth.user?.name ?? ''),
)

let slideTimer: ReturnType<typeof setInterval> | null = null

function startSlideTimer() {
  slideTimer = setInterval(() => {
    bannerSlide.value = (bannerSlide.value + 1) % bannerSlides.length
  }, 4500)
}

function goSlide(idx: number) {
  bannerSlide.value = idx
  if (slideTimer) clearInterval(slideTimer)
  startSlideTimer()
}

onMounted(async () => {
  startSlideTimer()
  await examStore.fetchExams()
})

const activeExams = computed(() =>
  examStore.exams.filter((e) => e.status === 'active'),
)

const upcomingExams = computed(() =>
  examStore.exams.filter((e) => {
    if (e.status !== 'active') return false
    if (!e.start_time) return true
    return new Date(e.start_time) > new Date()
  }),
)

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

function goToExam(id: number) {
  router.push(`/exams/${id}/take`)
}

function goToExams() {
  router.push('/exams')
}
</script>

<template>
  <AppLayout>
    <div class="dashboard">

      <!-- ── Greeting Banner ─────────────────────────────────────────────── -->
      <div class="banner" @click.stop>
        <div class="banner-text">
          <h2 class="banner-title">{{ currentTitle }}</h2>
          <p class="banner-body">{{ currentSlide?.body }}</p>
        </div>

        <!-- Slide dots -->
        <div class="banner-dots">
          <button
            v-for="(_, i) in bannerSlides"
            :key="i"
            class="dot"
            :class="{ active: bannerSlide === i }"
            @click="goSlide(i)"
            :aria-label="`Go to slide ${i + 1}`"
          />
        </div>
      </div>

      <!-- ── Stats row ───────────────────────────────────────────────────── -->
      <div class="stats-row">
        <div class="stat-card">
          <div class="stat-icon blue">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
              <polyline points="14 2 14 8 20 8"/>
              <line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>
            </svg>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ examStore.exams.length }}</span>
            <span class="stat-label">Total Exams</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon green">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="9 11 12 14 22 4"/>
              <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>
            </svg>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ activeExams.length }}</span>
            <span class="stat-label">Active Exams</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon orange">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="10"/>
              <polyline points="12 6 12 12 16 14"/>
            </svg>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ upcomingExams.length }}</span>
            <span class="stat-label">Upcoming</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon purple">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <line x1="18" y1="20" x2="18" y2="10"/>
              <line x1="12" y1="20" x2="12" y2="4"/>
              <line x1="6" y1="20" x2="6" y2="14"/>
            </svg>
          </div>
          <div class="stat-info">
            <span class="stat-value">{{ auth.user?.has_face ? '✓' : '✗' }}</span>
            <span class="stat-label">Face Registered</span>
          </div>
        </div>
      </div>

      <!-- ── Face registration notice ───────────────────────────────────── -->
      <div v-if="!auth.user?.has_face" class="face-notice">
        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24"
          fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10"/>
          <line x1="12" y1="8" x2="12" y2="12"/>
          <line x1="12" y1="16" x2="12.01" y2="16"/>
        </svg>
        <span>
          <strong>Action Required:</strong> You haven't registered your face yet.
          Face registration is required before you can take any exam.
        </span>
        <router-link to="/settings" class="notice-action">Register now →</router-link>
      </div>

      <!-- ── Available Exams ─────────────────────────────────────────────── -->
      <div class="section">
        <div class="section-header">
          <h3 class="section-title">Available Exams</h3>
          <button class="section-action" @click="goToExams">View all</button>
        </div>

        <!-- Loading -->
        <div v-if="examStore.loading" class="loading-state">
          <div class="skeleton-card" v-for="i in 3" :key="i" />
        </div>

        <!-- Empty -->
        <div v-else-if="activeExams.length === 0" class="empty-state">
          <div class="empty-icon">
            <svg xmlns="http://www.w3.org/2000/svg" width="56" height="56" viewBox="0 0 24 24"
              fill="none" stroke="#d1d5db" stroke-width="1" stroke-linecap="round" stroke-linejoin="round">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
              <polyline points="14 2 14 8 20 8"/>
              <line x1="16" y1="13" x2="8" y2="13"/>
              <line x1="16" y1="17" x2="8" y2="17"/>
            </svg>
          </div>
          <p class="empty-title">No Active Exams</p>
          <p class="empty-sub">
            There are no active exams at the moment. Check back later or
            contact your lecturer.
          </p>
        </div>

        <!-- Exam cards -->
        <div v-else class="exam-grid">
          <div
            v-for="exam in activeExams.slice(0, 6)"
            :key="exam.id"
            class="exam-card"
            @click="goToExam(exam.id)"
          >
            <!-- Card header strip -->
            <div class="card-strip" />

            <div class="card-body">
              <!-- Course code + status badge -->
              <div class="card-top-row">
                <span class="course-code">{{ exam.course_code || 'EXAM' }}</span>
                <span
                  class="status-badge"
                  :style="{ background: statusColor(exam.status) + '20', color: statusColor(exam.status) }"
                >
                  <span
                    class="status-dot"
                    :style="{ background: statusColor(exam.status) }"
                  />
                  {{ exam.status }}
                </span>
              </div>

              <!-- Title -->
              <h4 class="card-title">{{ exam.title }}</h4>

              <!-- Meta info -->
              <div class="card-meta">
                <span class="meta-item">
                  <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="12" r="10"/>
                    <polyline points="12 6 12 12 16 14"/>
                  </svg>
                  {{ exam.duration_minutes }} min
                </span>
                <span v-if="exam.start_time" class="meta-item">
                  <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="3" y="4" width="18" height="18" rx="2" ry="2"/>
                    <line x1="16" y1="2" x2="16" y2="6"/>
                    <line x1="8" y1="2" x2="8" y2="6"/>
                    <line x1="3" y1="10" x2="21" y2="10"/>
                  </svg>
                  {{ formatDate(exam.start_time) }}
                </span>
              </div>

              <!-- Description -->
              <p v-if="exam.description" class="card-desc">{{ exam.description }}</p>

              <!-- CTA -->
              <button class="card-cta" @click.stop="goToExam(exam.id)">
                Start Exam
                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                  fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                  <polyline points="9 18 15 12 9 6"/>
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>

    </div>
  </AppLayout>
</template>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 24px;
  max-width: 900px;
}

/* ── Banner ─────────────────────────────────────────────────────────────────── */
.banner {
  background: linear-gradient(135deg, #1565c0 0%, #1976d2 60%, #2196f3 100%);
  border-radius: 14px;
  padding: 28px 32px 22px;
  color: #ffffff;
  position: relative;
  overflow: hidden;
  cursor: default;
  min-height: 130px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.banner::before {
  content: '';
  position: absolute;
  top: -60px;
  right: -60px;
  width: 220px;
  height: 220px;
  background: rgba(255, 255, 255, 0.06);
  border-radius: 50%;
  pointer-events: none;
}

.banner::after {
  content: '';
  position: absolute;
  bottom: -80px;
  right: 80px;
  width: 160px;
  height: 160px;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 50%;
  pointer-events: none;
}

.banner-text {
  position: relative;
  z-index: 1;
}

.banner-title {
  font-size: 22px;
  font-weight: 700;
  margin: 0 0 8px;
  letter-spacing: -0.01em;
  line-height: 1.25;
}

.banner-body {
  font-size: 13.5px;
  line-height: 1.6;
  opacity: 0.88;
  margin: 0;
  max-width: 600px;
}

.banner-dots {
  display: flex;
  gap: 7px;
  margin-top: 18px;
  position: relative;
  z-index: 1;
}

.dot {
  width: 24px;
  height: 4px;
  border-radius: 2px;
  background: rgba(255, 255, 255, 0.35);
  border: none;
  cursor: pointer;
  padding: 0;
  transition: background 0.2s, width 0.2s;
}

.dot.active {
  background: rgba(255, 255, 255, 0.95);
  width: 32px;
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
  padding: 16px 18px;
  display: flex;
  align-items: center;
  gap: 14px;
  border: 1px solid #eee;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  transition: box-shadow 0.15s;
}

.stat-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}

.stat-icon {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon.blue   { background: #e8f0fe; color: #1565c0; }
.stat-icon.green  { background: #f0fdf4; color: #16a34a; }
.stat-icon.orange { background: #fff7ed; color: #ea580c; }
.stat-icon.purple { background: #f5f3ff; color: #7c3aed; }

.stat-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.stat-value {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1;
}

.stat-label {
  font-size: 12px;
  color: #6b7280;
}

/* ── Face notice ────────────────────────────────────────────────────────────── */
.face-notice {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  background: #fff7ed;
  border: 1px solid #fed7aa;
  border-radius: 10px;
  padding: 14px 18px;
  font-size: 13.5px;
  color: #92400e;
  line-height: 1.5;
}

.face-notice svg {
  flex-shrink: 0;
  margin-top: 1px;
  color: #f59e0b;
}

.face-notice span {
  flex: 1;
}

.notice-action {
  flex-shrink: 0;
  color: #d97706;
  font-weight: 600;
  text-decoration: none;
  white-space: nowrap;
  transition: color 0.12s;
}

.notice-action:hover {
  color: #b45309;
  text-decoration: underline;
}

/* ── Section ────────────────────────────────────────────────────────────────── */
.section {
  background: #ffffff;
  border-radius: 14px;
  border: 1px solid #eee;
  padding: 20px 24px 24px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.section-title {
  font-size: 17px;
  font-weight: 700;
  color: #1565c0;
  margin: 0;
}

.section-action {
  font-size: 13px;
  color: #1565c0;
  background: none;
  border: none;
  cursor: pointer;
  font-weight: 500;
  padding: 4px 8px;
  border-radius: 6px;
  transition: background 0.12s;
}

.section-action:hover {
  background: #e8f0fe;
}

/* ── Loading skeletons ──────────────────────────────────────────────────────── */
.loading-state {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.skeleton-card {
  height: 180px;
  border-radius: 10px;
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
  text-align: center;
  padding: 40px 20px;
}

.empty-icon {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}

.empty-title {
  font-size: 16px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 8px;
}

.empty-sub {
  font-size: 13.5px;
  color: #9ca3af;
  line-height: 1.6;
  max-width: 360px;
  margin: 0 auto;
}

/* ── Exam grid ──────────────────────────────────────────────────────────────── */
.exam-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.exam-card {
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  overflow: hidden;
  cursor: pointer;
  transition:
    transform 0.15s,
    box-shadow 0.15s;
  background: #ffffff;
}

.exam-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(21, 101, 192, 0.12);
  border-color: #c5d8f8;
}

.card-strip {
  height: 5px;
  background: linear-gradient(90deg, #1565c0, #42a5f5);
}

.card-body {
  padding: 16px 18px 18px;
}

.card-top-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}

.course-code {
  font-size: 11px;
  font-weight: 700;
  color: #1565c0;
  background: #e8f0fe;
  padding: 3px 8px;
  border-radius: 4px;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.status-badge {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  font-weight: 600;
  padding: 3px 8px;
  border-radius: 20px;
  text-transform: capitalize;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}

.card-title {
  font-size: 14.5px;
  font-weight: 600;
  color: #1a1a2e;
  margin: 0 0 10px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 10px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: #6b7280;
}

.card-desc {
  font-size: 12.5px;
  color: #6b7280;
  line-height: 1.5;
  margin: 0 0 14px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-cta {
  display: flex;
  align-items: center;
  gap: 6px;
  background: #1565c0;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, transform 0.1s;
  width: 100%;
  justify-content: center;
}

.card-cta:hover {
  background: #0d47a1;
  transform: translateY(-1px);
}

/* ── Responsive ─────────────────────────────────────────────────────────────── */
@media (max-width: 900px) {
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .stats-row {
    grid-template-columns: 1fr 1fr;
  }

  .banner-title {
    font-size: 18px;
  }
}
</style>
