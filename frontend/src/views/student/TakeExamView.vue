<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useExamStore } from '@/stores/exam'
import { useAuthStore } from '@/stores/auth'
import axios from 'axios'

// ── Route params ───────────────────────────────────────────────────────────────
const route  = useRoute()
const router = useRouter()
const examId = Number(route.params.id)

// ── Stores ─────────────────────────────────────────────────────────────────────
const examStore = useExamStore()
const authStore = useAuthStore()

// ── Exam state ─────────────────────────────────────────────────────────────────
const loading       = ref(true)
const error         = ref<string | null>(null)
const currentIndex  = ref(0)
const answers       = ref<Record<string, string>>({})   // { questionId: 'A'|'B'|'C'|'D' }
const submitting    = ref(false)
const submitted     = ref(false)
const submitResult  = ref<{ score: number; earned_marks: number; total_marks: number } | null>(null)
const showConfirm   = ref(false)

// ── Timer ──────────────────────────────────────────────────────────────────────
const timeLeft      = ref(0)   // seconds
let   timerInterval: ReturnType<typeof setInterval> | null = null

const timeDisplay = computed(() => {
  const h = Math.floor(timeLeft.value / 3600)
  const m = Math.floor((timeLeft.value % 3600) / 60)
  const s = timeLeft.value % 60
  if (h > 0) {
    return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  }
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
})

const timerColor = computed(() => {
  if (timeLeft.value <= 60)   return '#dc2626'   // red — last minute
  if (timeLeft.value <= 300)  return '#d97706'   // amber — last 5 min
  return '#16a34a'                                // green
})

const timerBg = computed(() => {
  if (timeLeft.value <= 60)  return '#fef2f2'
  if (timeLeft.value <= 300) return '#fff7ed'
  return '#f0fdf4'
})

function startTimer(durationSeconds: number) {
  timeLeft.value = durationSeconds
  timerInterval = setInterval(() => {
    if (timeLeft.value <= 0) {
      clearInterval(timerInterval!)
      autoSubmit()
      return
    }
    timeLeft.value--
  }, 1000)
}

async function autoSubmit() {
  if (!submitted.value) {
    await doSubmit()
  }
}

// ── Webcam proctoring ──────────────────────────────────────────────────────────
const videoEl         = ref<HTMLVideoElement | null>(null)
const canvasEl        = ref<HTMLCanvasElement | null>(null)
const webcamReady     = ref(false)
const webcamError     = ref<string | null>(null)
const proctorStatus   = ref<'ok' | 'warning' | 'error' | 'idle'>('idle')
const lastCheckTime   = ref<string>('')
let   webcamStream: MediaStream | null = null
let   proctorInterval: ReturnType<typeof setInterval> | null = null

async function initWebcam() {
  try {
    webcamStream = await navigator.mediaDevices.getUserMedia({
      video: { width: 320, height: 240, facingMode: 'user' },
    })
    if (videoEl.value) {
      videoEl.value.srcObject = webcamStream
      videoEl.value.play()
      webcamReady.value = true
      webcamError.value = null
      // Start proctoring loop — every 30 seconds
      startProctorLoop()
    }
  } catch (err: any) {
    webcamError.value = 'Camera access denied. Please allow camera access to continue.'
    webcamReady.value = false
    console.warn('Webcam error:', err)
  }
}

function startProctorLoop() {
  // Run once immediately, then every 30s
  captureAndVerify()
  proctorInterval = setInterval(captureAndVerify, 30_000)
}

async function captureAndVerify() {
  if (!webcamReady.value || !videoEl.value || !canvasEl.value) return

  const canvas  = canvasEl.value
  const video   = videoEl.value
  const ctx     = canvas.getContext('2d')
  if (!ctx) return

  canvas.width  = video.videoWidth  || 320
  canvas.height = video.videoHeight || 240
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height)

  const frame = canvas.toDataURL('image/jpeg', 0.75)

  try {
    const { data } = await axios.post('/api/proctor/verify', {
      exam_id: examId,
      frame,
    })
    proctorStatus.value = data.verified ? 'ok' : 'warning'
    lastCheckTime.value = new Date().toLocaleTimeString('en-GB', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    })
  } catch {
    proctorStatus.value = 'error'
  }
}

function stopWebcam() {
  if (proctorInterval) { clearInterval(proctorInterval); proctorInterval = null }
  if (webcamStream)    { webcamStream.getTracks().forEach((t) => t.stop()); webcamStream = null }
  webcamReady.value = false
}

// ── Current question ───────────────────────────────────────────────────────────
const questions   = computed(() => examStore.currentExam?.questions ?? [])
const currentQ    = computed(() => questions.value[currentIndex.value] ?? null)
const totalQ      = computed(() => questions.value.length)
const answeredCount = computed(() => Object.keys(answers.value).length)

const progressPct = computed(() =>
  totalQ.value > 0 ? Math.round((answeredCount.value / totalQ.value) * 100) : 0,
)

function selectAnswer(option: string) {
  if (!currentQ.value || submitted.value) return
  answers.value[String(currentQ.value.id)] = option
}

function goTo(idx: number) {
  if (idx >= 0 && idx < totalQ.value) currentIndex.value = idx
}

function prev() { goTo(currentIndex.value - 1) }
function next() { goTo(currentIndex.value + 1) }

function qStatus(idx: number): 'current' | 'answered' | 'unanswered' {
  const q = questions.value[idx]
  if (!q) return 'unanswered'
  if (idx === currentIndex.value) return 'current'
  return answers.value[String(q.id)] ? 'answered' : 'unanswered'
}

// ── Submit ─────────────────────────────────────────────────────────────────────
function confirmSubmit() {
  showConfirm.value = true
}

function cancelConfirm() {
  showConfirm.value = false
}

async function doSubmit() {
  submitting.value  = true
  showConfirm.value = false
  try {
    const result = await examStore.submitExam(examId, answers.value)
    submitResult.value = result
    submitted.value    = true
    stopWebcam()
    if (timerInterval) { clearInterval(timerInterval); timerInterval = null }
  } catch (err: any) {
    error.value = err.response?.data?.error ?? 'Failed to submit exam. Please try again.'
  } finally {
    submitting.value = false
  }
}

// ── Lifecycle ──────────────────────────────────────────────────────────────────
onMounted(async () => {
  try {
    const exam = await examStore.fetchExam(examId)
    await examStore.startExam(examId)
    timeLeft.value = (exam.duration_minutes ?? 60) * 60
    startTimer(timeLeft.value)
    await initWebcam()
  } catch (err: any) {
    error.value = err.response?.data?.error ?? 'Failed to load exam.'
  } finally {
    loading.value = false
  }
})

onBeforeUnmount(() => {
  if (timerInterval)   clearInterval(timerInterval)
  if (proctorInterval) clearInterval(proctorInterval)
  stopWebcam()
})

// Warn on page leave
watch(submitted, (val) => {
  if (!val) {
    window.addEventListener('beforeunload', warnLeave)
  } else {
    window.removeEventListener('beforeunload', warnLeave)
  }
}, { immediate: true })

function warnLeave(e: BeforeUnloadEvent) {
  e.preventDefault()
  e.returnValue = ''
}

// Option helpers
function optionText(opt: string, q: typeof currentQ.value): string {
  if (!q) return ''
  switch (opt) {
    case 'A': return q.option_a
    case 'B': return q.option_b
    case 'C': return q.option_c
    case 'D': return q.option_d
    default:  return ''
  }
}
</script>

<template>
  <!-- ── Loading ─────────────────────────────────────────────────────────────── -->
  <div v-if="loading" class="full-center">
    <div class="big-spinner" />
    <p class="loading-text">Loading exam…</p>
  </div>

  <!-- ── Error ───────────────────────────────────────────────────────────────── -->
  <div v-else-if="error && !submitted" class="full-center">
    <div class="error-box">
      <svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24"
        fill="none" stroke="#dc2626" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="10"/>
        <line x1="12" y1="8" x2="12" y2="12"/>
        <line x1="12" y1="16" x2="12.01" y2="16"/>
      </svg>
      <h2>Unable to load exam</h2>
      <p>{{ error }}</p>
      <button class="btn-primary" @click="router.push('/exams')">Back to Exams</button>
    </div>
  </div>

  <!-- ── Submitted / Result screen ────────────────────────────────────────────── -->
  <div v-else-if="submitted && submitResult" class="result-screen">
    <div class="result-card">
      <!-- Score circle -->
      <div
        class="result-circle"
        :style="{
          background: submitResult.score >= 50
            ? 'linear-gradient(135deg, #16a34a, #22c55e)'
            : 'linear-gradient(135deg, #dc2626, #ef4444)',
        }"
      >
        <span class="result-pct">{{ submitResult.score.toFixed(1) }}%</span>
        <span class="result-label-sm">Score</span>
      </div>

      <h1 class="result-title">
        {{ submitResult.score >= 50 ? '🎉 Congratulations!' : '📋 Exam Submitted' }}
      </h1>
      <p class="result-sub">
        You {{ submitResult.score >= 50 ? 'passed' : 'did not pass' }} this examination.
      </p>

      <div class="result-stats">
        <div class="result-stat">
          <span class="rstat-val">{{ submitResult.earned_marks }}</span>
          <span class="rstat-lab">Marks Earned</span>
        </div>
        <div class="result-stat-divider" />
        <div class="result-stat">
          <span class="rstat-val">{{ submitResult.total_marks }}</span>
          <span class="rstat-lab">Total Marks</span>
        </div>
        <div class="result-stat-divider" />
        <div class="result-stat">
          <span class="rstat-val">{{ answeredCount }}</span>
          <span class="rstat-lab">Answered</span>
        </div>
        <div class="result-stat-divider" />
        <div class="result-stat">
          <span class="rstat-val">{{ totalQ - answeredCount }}</span>
          <span class="rstat-lab">Skipped</span>
        </div>
      </div>

      <div class="result-actions">
        <button class="btn-outline" @click="router.push('/results')">View My Results</button>
        <button class="btn-primary" @click="router.push('/dashboard')">Back to Dashboard</button>
      </div>
    </div>
  </div>

  <!-- ── Exam shell ───────────────────────────────────────────────────────────── -->
  <div v-else-if="examStore.currentExam" class="exam-shell">

    <!-- ╔══════════════════════════════════╗ -->
    <!-- ║           TOP BAR               ║ -->
    <!-- ╚══════════════════════════════════╝ -->
    <header class="exam-header">
      <!-- Left: title + course -->
      <div class="exam-header-left">
        <div class="exam-title-group">
          <span class="exam-course-tag">{{ examStore.currentExam.course_code || 'EXAM' }}</span>
          <h1 class="exam-title">{{ examStore.currentExam.title }}</h1>
        </div>
      </div>

      <!-- Center: Timer -->
      <div
        class="exam-timer"
        :style="{ background: timerBg, color: timerColor, borderColor: timerColor + '40' }"
      >
        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
          fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
        </svg>
        <span class="timer-digits">{{ timeDisplay }}</span>
        <span class="timer-label">remaining</span>
      </div>

      <!-- Right: proctor status + submit -->
      <div class="exam-header-right">
        <!-- Proctor indicator -->
        <div
          class="proctor-badge"
          :class="proctorStatus"
          :title="proctorStatus === 'ok' ? `Face verified · ${lastCheckTime}`
            : proctorStatus === 'warning' ? 'Face mismatch detected'
            : proctorStatus === 'error' ? 'Check failed — no face detected'
            : 'Proctoring initialising…'"
        >
          <span class="proctor-dot" />
          <span class="proctor-label">
            {{ proctorStatus === 'ok'      ? 'Verified'
               : proctorStatus === 'warning' ? 'Mismatch'
               : proctorStatus === 'error'   ? 'No Face'
               : 'Proctoring…' }}
          </span>
        </div>

        <button
          class="btn-submit-header"
          :disabled="submitting"
          @click="confirmSubmit"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="20 6 9 17 4 12"/>
          </svg>
          Submit Exam
        </button>
      </div>
    </header>

    <!-- Progress bar -->
    <div class="progress-track">
      <div
        class="progress-fill"
        :style="{ width: `${progressPct}%` }"
      />
    </div>

    <!-- ╔══════════════════════════════════╗ -->
    <!-- ║            BODY                 ║ -->
    <!-- ╚══════════════════════════════════╝ -->
    <div class="exam-body">

      <!-- ── Left: question nav panel ──────────────────────────────────────── -->
      <aside class="q-nav-panel">
        <div class="q-nav-header">
          <span class="q-nav-title">Questions</span>
          <span class="q-nav-progress">{{ answeredCount }}/{{ totalQ }}</span>
        </div>

        <div class="q-nav-grid">
          <button
            v-for="(q, idx) in questions"
            :key="q.id"
            class="q-nav-btn"
            :class="qStatus(idx)"
            @click="goTo(idx)"
            :title="`Question ${idx + 1}${answers[String(q.id)] ? ` — answered: ${answers[String(q.id)]}` : ''}`"
          >
            {{ idx + 1 }}
          </button>
        </div>

        <!-- Legend -->
        <div class="q-nav-legend">
          <span class="legend-item">
            <span class="legend-dot current" /> Current
          </span>
          <span class="legend-item">
            <span class="legend-dot answered" /> Answered
          </span>
          <span class="legend-item">
            <span class="legend-dot unanswered" /> Unanswered
          </span>
        </div>

        <!-- Webcam feed -->
        <div class="webcam-section">
          <div class="webcam-title-row">
            <svg xmlns="http://www.w3.org/2000/svg" width="13" height="13" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M23 7l-7 5 7 5V7z"/>
              <rect x="1" y="5" width="15" height="14" rx="2" ry="2"/>
            </svg>
            <span>Proctoring Camera</span>
          </div>

          <div class="webcam-frame">
            <video
              ref="videoEl"
              class="webcam-video"
              autoplay
              muted
              playsinline
            />
            <canvas ref="canvasEl" class="webcam-canvas" />

            <div v-if="!webcamReady" class="webcam-placeholder">
              <svg v-if="!webcamError" xmlns="http://www.w3.org/2000/svg" width="28" height="28"
                viewBox="0 0 24 24" fill="none" stroke="#9ca3af" stroke-width="1.5"
                stroke-linecap="round" stroke-linejoin="round">
                <path d="M23 7l-7 5 7 5V7z"/>
                <rect x="1" y="5" width="15" height="14" rx="2" ry="2"/>
              </svg>
              <svg v-else xmlns="http://www.w3.org/2000/svg" width="28" height="28"
                viewBox="0 0 24 24" fill="none" stroke="#dc2626" stroke-width="1.5"
                stroke-linecap="round" stroke-linejoin="round">
                <line x1="1" y1="1" x2="23" y2="23"/>
                <path d="M21 21H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h3m3-3h6l2 3h4a2 2 0 0 1 2 2v9.34"/>
              </svg>
              <span class="webcam-placeholder-text">
                {{ webcamError ?? 'Starting camera…' }}
              </span>
            </div>

            <!-- Status overlay badge -->
            <div
              v-if="webcamReady"
              class="webcam-status-overlay"
              :class="proctorStatus"
            >
              <span class="webcam-dot" />
              LIVE
            </div>
          </div>

          <p v-if="webcamError" class="webcam-error-text">
            {{ webcamError }}
          </p>
          <p v-if="lastCheckTime" class="webcam-last-check">
            Last check: {{ lastCheckTime }}
          </p>
        </div>
      </aside>

      <!-- ── Main: question content ─────────────────────────────────────────── -->
      <main class="q-main" v-if="currentQ">
        <!-- Question header -->
        <div class="q-header">
          <span class="q-number">Question {{ currentIndex + 1 }} of {{ totalQ }}</span>
          <span class="q-marks">{{ currentQ.marks }} mark{{ currentQ.marks > 1 ? 's' : '' }}</span>
        </div>

        <!-- Question text -->
        <div class="q-text-card">
          <p class="q-text">{{ currentQ.question_text }}</p>
        </div>

        <!-- Options -->
        <div class="q-options">
          <button
            v-for="opt in ['A', 'B', 'C', 'D']"
            :key="opt"
            class="q-option"
            :class="{
              selected: answers[String(currentQ.id)] === opt,
              disabled: submitted,
            }"
            @click="selectAnswer(opt)"
          >
            <span class="opt-letter" :class="{ selected: answers[String(currentQ.id)] === opt }">
              {{ opt }}
            </span>
            <span class="opt-text">{{ optionText(opt, currentQ) }}</span>
            <span
              v-if="answers[String(currentQ.id)] === opt"
              class="opt-check"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"
                stroke-linejoin="round">
                <polyline points="20 6 9 17 4 12"/>
              </svg>
            </span>
          </button>
        </div>

        <!-- Navigation footer -->
        <div class="q-nav-footer">
          <button
            class="btn-nav prev"
            :disabled="currentIndex === 0"
            @click="prev"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"
              stroke-linejoin="round">
              <polyline points="15 18 9 12 15 6"/>
            </svg>
            Previous
          </button>

          <div class="nav-center-info">
            <span class="answered-info">
              {{ answeredCount }} of {{ totalQ }} answered
            </span>
            <div class="mini-progress">
              <div class="mini-fill" :style="{ width: progressPct + '%' }" />
            </div>
          </div>

          <button
            v-if="currentIndex < totalQ - 1"
            class="btn-nav next"
            @click="next"
          >
            Next
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"
              stroke-linejoin="round">
              <polyline points="9 18 15 12 9 6"/>
            </svg>
          </button>

          <button
            v-else
            class="btn-nav submit-nav"
            @click="confirmSubmit"
            :disabled="submitting"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"
              stroke-linejoin="round">
              <polyline points="20 6 9 17 4 12"/>
            </svg>
            Submit Exam
          </button>
        </div>
      </main>

    </div><!-- end exam-body -->

    <!-- ── Confirm submit modal ─────────────────────────────────────────────── -->
    <Transition name="modal">
      <div v-if="showConfirm" class="modal-overlay" @click.self="cancelConfirm">
        <div class="modal-card">
          <div class="modal-icon">
            <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24"
              fill="none" stroke="#1565c0" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="10"/>
              <line x1="12" y1="8" x2="12" y2="12"/>
              <line x1="12" y1="16" x2="12.01" y2="16"/>
            </svg>
          </div>
          <h2 class="modal-title">Submit Exam?</h2>
          <p class="modal-body">
            You have answered
            <strong>{{ answeredCount }} out of {{ totalQ }}</strong> questions.
            <span v-if="totalQ - answeredCount > 0">
              <strong>{{ totalQ - answeredCount }}</strong> question{{ totalQ - answeredCount > 1 ? 's are' : ' is' }}
              still unanswered.
            </span>
            Once submitted, you cannot change your answers.
          </p>

          <div class="modal-stats">
            <div class="modal-stat green">
              <span class="mstat-val">{{ answeredCount }}</span>
              <span class="mstat-lab">Answered</span>
            </div>
            <div class="modal-stat red">
              <span class="mstat-val">{{ totalQ - answeredCount }}</span>
              <span class="mstat-lab">Unanswered</span>
            </div>
            <div class="modal-stat blue">
              <span class="mstat-val">{{ timeDisplay }}</span>
              <span class="mstat-lab">Time Left</span>
            </div>
          </div>

          <div class="modal-actions">
            <button class="btn-cancel" @click="cancelConfirm" :disabled="submitting">
              Continue Exam
            </button>
            <button class="btn-confirm" @click="doSubmit" :disabled="submitting">
              <span v-if="submitting" class="mini-spinner" />
              <span v-else>Yes, Submit</span>
            </button>
          </div>
        </div>
      </div>
    </Transition>

  </div><!-- end exam-shell -->
</template>

<style scoped>
/* ═══════════════════════════════════════════════════════════════════════════════
   BASE / FULL-PAGE STATES
═══════════════════════════════════════════════════════════════════════════════ */
.full-center {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 20px;
  background: #f0f2f5;
}

.big-spinner {
  width: 48px;
  height: 48px;
  border: 4px solid #e8f0fe;
  border-top-color: #1565c0;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.loading-text {
  font-size: 15px;
  color: #6b7280;
  margin: 0;
}

.error-box {
  background: #ffffff;
  border-radius: 16px;
  padding: 40px 48px;
  text-align: center;
  border: 1px solid #fecaca;
  max-width: 420px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.08);
}

.error-box h2 {
  font-size: 18px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0;
}

.error-box p {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
  line-height: 1.5;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* ═══════════════════════════════════════════════════════════════════════════════
   RESULT SCREEN
═══════════════════════════════════════════════════════════════════════════════ */
.result-screen {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f0f2f5;
  padding: 24px;
}

.result-card {
  background: #ffffff;
  border-radius: 20px;
  padding: 48px 56px;
  max-width: 560px;
  width: 100%;
  text-align: center;
  box-shadow: 0 8px 40px rgba(0,0,0,0.1);
  border: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.result-circle {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
}

.result-pct {
  font-size: 26px;
  font-weight: 800;
  color: #ffffff;
  line-height: 1;
}

.result-label-sm {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.8);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.result-title {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0;
}

.result-sub {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
  line-height: 1.5;
}

/* ── Result stats ───────────────────────────────────────────────────────────── */
.result-stats {
  display: flex;
  align-items: center;
  gap: 0;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  overflow: hidden;
  width: 100%;
}

.result-stat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 16px 12px;
}

.result-stat-divider {
  width: 1px;
  height: 48px;
  background: #e5e7eb;
  flex-shrink: 0;
}

.rstat-val {
  font-size: 22px;
  font-weight: 800;
  color: #1a1a2e;
  line-height: 1;
}

.rstat-lab {
  font-size: 11px;
  color: #9ca3af;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.result-actions {
  display: flex;
  gap: 12px;
  width: 100%;
  justify-content: center;
  flex-wrap: wrap;
}

.btn-primary {
  padding: 11px 24px;
  background: #1565c0;
  color: #ffffff;
  border: none;
  border-radius: 9px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, box-shadow 0.15s;
}

.btn-primary:hover {
  background: #0d47a1;
  box-shadow: 0 4px 14px rgba(21, 101, 192, 0.3);
}

.btn-outline {
  padding: 11px 24px;
  background: transparent;
  color: #1565c0;
  border: 1.5px solid #1565c0;
  border-radius: 9px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s;
}

.btn-outline:hover {
  background: #e8f0fe;
}

/* ═══════════════════════════════════════════════════════════════════════════════
   EXAM SHELL
═══════════════════════════════════════════════════════════════════════════════ */
.exam-shell {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: #f0f2f5;
}

/* ── Header ─────────────────────────────────────────────────────────────────── */
.exam-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 0 24px;
  height: 60px;
  background: #ffffff;
  border-bottom: 1px solid #e8eaed;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  position: sticky;
  top: 0;
  z-index: 100;
}

.exam-header-left {
  flex: 1;
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 12px;
}

.exam-title-group {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.exam-course-tag {
  font-size: 11px;
  font-weight: 700;
  background: #e8f0fe;
  color: #1565c0;
  padding: 3px 9px;
  border-radius: 5px;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  white-space: nowrap;
  flex-shrink: 0;
}

.exam-title {
  font-size: 15px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* ── Timer ──────────────────────────────────────────────────────────────────── */
.exam-timer {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 18px;
  border-radius: 10px;
  border: 1.5px solid;
  flex-shrink: 0;
  transition: background 0.3s, color 0.3s;
}

.timer-digits {
  font-size: 18px;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
  letter-spacing: 0.02em;
  line-height: 1;
}

.timer-label {
  font-size: 11px;
  font-weight: 500;
  opacity: 0.75;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

/* ── Header right ───────────────────────────────────────────────────────────── */
.exam-header-right {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

/* ── Proctor badge ──────────────────────────────────────────────────────────── */
.proctor-badge {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 600;
  background: #f3f4f6;
  color: #6b7280;
  border: 1px solid #e5e7eb;
  transition: background 0.2s, color 0.2s;
}

.proctor-badge.ok {
  background: #f0fdf4;
  color: #16a34a;
  border-color: #bbf7d0;
}

.proctor-badge.warning {
  background: #fff7ed;
  color: #ea580c;
  border-color: #fed7aa;
}

.proctor-badge.error {
  background: #fef2f2;
  color: #dc2626;
  border-color: #fecaca;
}

.proctor-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
  flex-shrink: 0;
  animation: pulse-dot 2s infinite;
}

.proctor-label {
  white-space: nowrap;
}

@keyframes pulse-dot {
  0%, 100% { opacity: 1; }
  50%       { opacity: 0.45; }
}

/* ── Submit header button ───────────────────────────────────────────────────── */
.btn-submit-header {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 9px 18px;
  background: #16a34a;
  color: #ffffff;
  border: none;
  border-radius: 9px;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.15s, box-shadow 0.15s, transform 0.1s;
  white-space: nowrap;
}

.btn-submit-header:hover:not(:disabled) {
  background: #15803d;
  box-shadow: 0 4px 14px rgba(34, 197, 94, 0.35);
  transform: translateY(-1px);
}

.btn-submit-header:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* ── Progress bar ───────────────────────────────────────────────────────────── */
.progress-track {
  height: 3px;
  background: #e8eaed;
  position: relative;
  flex-shrink: 0;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #1565c0, #42a5f5);
  transition: width 0.5s cubic-bezier(0.4, 0, 0.2, 1);
  border-radius: 0 2px 2px 0;
}

/* ═══════════════════════════════════════════════════════════════════════════════
   EXAM BODY
═══════════════════════════════════════════════════════════════════════════════ */
.exam-body {
  flex: 1;
  display: flex;
  gap: 0;
  overflow: hidden;
  height: calc(100vh - 63px);
}

/* ── Question nav panel ─────────────────────────────────────────────────────── */
.q-nav-panel {
  width: 220px;
  min-width: 220px;
  background: #ffffff;
  border-right: 1px solid #e8eaed;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  padding: 16px;
  gap: 16px;
  flex-shrink: 0;
}

.q-nav-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.q-nav-title {
  font-size: 12px;
  font-weight: 700;
  color: #374151;
  text-transform: uppercase;
  letter-spacing: 0.07em;
}

.q-nav-progress {
  font-size: 12px;
  font-weight: 700;
  color: #1565c0;
  background: #e8f0fe;
  padding: 3px 8px;
  border-radius: 20px;
}

/* ── Question number grid ───────────────────────────────────────────────────── */
.q-nav-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 5px;
}

.q-nav-btn {
  aspect-ratio: 1;
  border-radius: 7px;
  font-size: 12px;
  font-weight: 600;
  border: 1.5px solid #e5e7eb;
  background: #fafafa;
  color: #6b7280;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.12s, color 0.12s, border-color 0.12s, transform 0.1s;
}

.q-nav-btn:hover {
  background: #f0f7ff;
  border-color: #93b4f5;
  color: #1565c0;
}

.q-nav-btn.current {
  background: #1565c0;
  border-color: #1565c0;
  color: #ffffff;
  font-weight: 800;
  transform: scale(1.08);
}

.q-nav-btn.answered {
  background: #f0fdf4;
  border-color: #86efac;
  color: #16a34a;
  font-weight: 700;
}

/* ── Legend ─────────────────────────────────────────────────────────────────── */
.q-nav-legend {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 11px;
  color: #6b7280;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 3px;
  flex-shrink: 0;
}

.legend-dot.current    { background: #1565c0; }
.legend-dot.answered   { background: #86efac; }
.legend-dot.unanswered { background: #e5e7eb; }

/* ── Webcam section ─────────────────────────────────────────────────────────── */
.webcam-section {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.webcam-title-row {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11px;
  font-weight: 700;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.webcam-frame {
  position: relative;
  border-radius: 10px;
  overflow: hidden;
  background: #0f172a;
  aspect-ratio: 4/3;
  border: 2px solid #e5e7eb;
}

.webcam-video {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  transform: scaleX(-1); /* mirror */
}

.webcam-canvas {
  display: none;
}

.webcam-placeholder {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background: #0f172a;
}

.webcam-placeholder-text {
  font-size: 11px;
  color: #9ca3af;
  text-align: center;
  padding: 0 8px;
  line-height: 1.4;
}

.webcam-status-overlay {
  position: absolute;
  top: 7px;
  left: 7px;
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 3px 8px;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.06em;
  background: rgba(22, 163, 74, 0.9);
  color: #ffffff;
}

.webcam-status-overlay.warning {
  background: rgba(234, 88, 12, 0.9);
}

.webcam-status-overlay.error {
  background: rgba(220, 38, 38, 0.9);
}

.webcam-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #ffffff;
  animation: pulse-dot 1.5s infinite;
  flex-shrink: 0;
}

.webcam-error-text {
  font-size: 11px;
  color: #dc2626;
  line-height: 1.4;
  margin: 0;
}

.webcam-last-check {
  font-size: 10.5px;
  color: #9ca3af;
  margin: 0;
}

/* ── Main question area ─────────────────────────────────────────────────────── */
.q-main {
  flex: 1;
  overflow-y: auto;
  padding: 28px 32px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.q-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.q-number {
  font-size: 13px;
  font-weight: 700;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.q-marks {
  font-size: 12px;
  font-weight: 700;
  color: #1565c0;
  background: #e8f0fe;
  padding: 4px 12px;
  border-radius: 20px;
}

/* ── Question text card ─────────────────────────────────────────────────────── */
.q-text-card {
  background: #ffffff;
  border-radius: 12px;
  padding: 22px 26px;
  border: 1.5px solid #e8eaed;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.q-text {
  font-size: 16px;
  line-height: 1.7;
  color: #1a1a2e;
  margin: 0;
  font-weight: 500;
}

/* ── Options ────────────────────────────────────────────────────────────────── */
.q-options {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.q-option {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 15px 18px;
  background: #ffffff;
  border: 1.5px solid #e5e7eb;
  border-radius: 12px;
  cursor: pointer;
  text-align: left;
  transition: border-color 0.15s, background 0.15s, transform 0.1s, box-shadow 0.15s;
  position: relative;
  width: 100%;
}

.q-option:hover:not(.disabled) {
  border-color: #93b4f5;
  background: #f0f7ff;
  transform: translateX(3px);
}

.q-option.selected {
  border-color: #1565c0;
  background: #e8f0fe;
  box-shadow: 0 0 0 3px rgba(21, 101, 192, 0.1);
  transform: translateX(3px);
}

.q-option.disabled {
  cursor: default;
  opacity: 0.7;
}

.opt-letter {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  background: #f3f4f6;
  color: #6b7280;
  font-size: 14px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background 0.15s, color 0.15s;
}

.opt-letter.selected {
  background: #1565c0;
  color: #ffffff;
}

.opt-text {
  flex: 1;
  font-size: 14.5px;
  color: #1a1a2e;
  line-height: 1.45;
}

.opt-check {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: #1565c0;
  color: #ffffff;
  flex-shrink: 0;
}

/* ── Navigation footer ──────────────────────────────────────────────────────── */
.q-nav-footer {
  display: flex;
  align-items: center;
  gap: 14px;
  padding-top: 8px;
  border-top: 1px solid #f3f4f6;
  margin-top: 8px;
}

.btn-nav {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 10px 20px;
  border-radius: 9px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, box-shadow 0.15s, transform 0.1s;
  white-space: nowrap;
  border: none;
}

.btn-nav:disabled {
  opacity: 0.4;
  cursor: not-allowed;
  transform: none !important;
}

.btn-nav.prev {
  background: #f3f4f6;
  color: #374151;
}

.btn-nav.prev:hover:not(:disabled) {
  background: #e5e7eb;
}

.btn-nav.next {
  background: #1565c0;
  color: #ffffff;
  margin-left: auto;
}

.btn-nav.next:hover:not(:disabled) {
  background: #0d47a1;
  box-shadow: 0 4px 12px rgba(21, 101, 192, 0.3);
  transform: translateX(2px);
}

.btn-nav.submit-nav {
  background: #16a34a;
  color: #ffffff;
  margin-left: auto;
}

.btn-nav.submit-nav:hover:not(:disabled) {
  background: #15803d;
  box-shadow: 0 4px 12px rgba(22, 163, 74, 0.3);
}

.nav-center-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.answered-info {
  font-size: 12px;
  color: #6b7280;
  font-weight: 500;
}

.mini-progress {
  width: 140px;
  height: 4px;
  background: #e5e7eb;
  border-radius: 2px;
  overflow: hidden;
}

.mini-fill {
  height: 100%;
  background: #1565c0;
  border-radius: 2px;
  transition: width 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

/* ═══════════════════════════════════════════════════════════════════════════════
   CONFIRMATION MODAL
═══════════════════════════════════════════════════════════════════════════════ */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 24px;
  backdrop-filter: blur(3px);
}

.modal-card {
  background: #ffffff;
  border-radius: 18px;
  padding: 36px 40px;
  max-width: 460px;
  width: 100%;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 18px;
  text-align: center;
}

.modal-icon {
  width: 64px;
  height: 64px;
  background: #e8f0fe;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-title {
  font-size: 20px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0;
}

.modal-body {
  font-size: 14px;
  color: #6b7280;
  line-height: 1.6;
  margin: 0;
}

.modal-stats {
  display: flex;
  gap: 0;
  background: #f8fafc;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  overflow: hidden;
  width: 100%;
}

.modal-stat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 14px 10px;
  border-right: 1px solid #e5e7eb;
}

.modal-stat:last-child {
  border-right: none;
}

.modal-stat.green .mstat-val { color: #16a34a; }
.modal-stat.red   .mstat-val { color: #dc2626; }
.modal-stat.blue  .mstat-val { color: #1565c0; }

.mstat-val {
  font-size: 20px;
  font-weight: 800;
  color: #1a1a2e;
  line-height: 1;
}

.mstat-lab {
  font-size: 10px;
  color: #9ca3af;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.modal-actions {
  display: flex;
  gap: 12px;
  width: 100%;
}

.btn-cancel {
  flex: 1;
  height: 44px;
  background: #f3f4f6;
  color: #374151;
  border: 1.5px solid #e5e7eb;
  border-radius: 9px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s;
}

.btn-cancel:hover:not(:disabled) {
  background: #e5e7eb;
}

.btn-cancel:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-confirm {
  flex: 1;
  height: 44px;
  background: #16a34a;
  color: #ffffff;
  border: none;
  border-radius: 9px;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: background 0.15s, box-shadow 0.15s;
}

.btn-confirm:hover:not(:disabled) {
  background: #15803d;
  box-shadow: 0 4px 14px rgba(22, 163, 74, 0.35);
}

.btn-confirm:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.mini-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.35);
  border-top-color: #ffffff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  flex-shrink: 0;
}

/* ── Modal transition ───────────────────────────────────────────────────────── */
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}

.modal-enter-active .modal-card,
.modal-leave-active .modal-card {
  transition: transform 0.2s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-from .modal-card,
.modal-leave-to .modal-card {
  transform: scale(0.94) translateY(10px);
}
</style>
