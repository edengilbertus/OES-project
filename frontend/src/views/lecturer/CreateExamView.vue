<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppLayout from '@/components/layout/AppLayout.vue'
import { useExamStore, type Question } from '@/stores/exam'

const route = useRoute()
const router = useRouter()
const examStore = useExamStore()

const isEdit = computed(() => !!route.params.id)
const examId = computed(() => (isEdit.value ? Number(route.params.id) : null))

// ── Exam form ──────────────────────────────────────────────────────────────────
const examForm = ref({
  title: '',
  course_code: '',
  description: '',
  duration_minutes: 60,
  start_time: '',
  end_time: '',
  status: 'draft' as 'draft' | 'active' | 'closed',
})

const examErrors = ref<Record<string, string>>({})
const savingExam = ref(false)
const examSaved = ref(false)
const savedExamId = ref<number | null>(null)
const activeExamId = computed(() => savedExamId.value ?? examId.value)

// ── Question builder ───────────────────────────────────────────────────────────
interface DraftQuestion {
  id?: number
  question_text: string
  option_a: string
  option_b: string
  option_c: string
  option_d: string
  correct_answer: string
  marks: number
  saving?: boolean
  saved?: boolean
  error?: string
}

const questions = ref<DraftQuestion[]>([])
const addingQuestion = ref(false)
const activeQuestionIdx = ref<number | null>(null)

const emptyQuestion = (): DraftQuestion => ({
  question_text: '',
  option_a: '',
  option_b: '',
  option_c: '',
  option_d: '',
  correct_answer: 'A',
  marks: 1,
  saving: false,
  saved: false,
  error: undefined,
})

// ── Stepper ────────────────────────────────────────────────────────────────────
const currentStep = ref(1) // 1 = exam details, 2 = questions, 3 = review & publish

// ── Load existing exam if editing ─────────────────────────────────────────────
onMounted(async () => {
  if (isEdit.value && examId.value) {
    try {
      const exam = await examStore.fetchExam(examId.value)
      examForm.value.title            = exam.title
      examForm.value.course_code      = exam.course_code ?? ''
      examForm.value.description      = exam.description ?? ''
      examForm.value.duration_minutes = exam.duration_minutes
      examForm.value.start_time       = exam.start_time ? exam.start_time.slice(0, 16) : ''
      examForm.value.end_time         = exam.end_time   ? exam.end_time.slice(0, 16)   : ''
      examForm.value.status           = exam.status as any
      savedExamId.value = exam.id
      examSaved.value   = true

      // Load questions
      if (exam.questions) {
        questions.value = exam.questions.map((q) => ({
          id: q.id,
          question_text: q.question_text,
          option_a: q.option_a,
          option_b: q.option_b,
          option_c: q.option_c,
          option_d: q.option_d,
          correct_answer: q.correct_answer ?? 'A',
          marks: q.marks,
          saved: true,
        }))
      }

      currentStep.value = 2
    } catch {
      // ignore, user can still fill in form
    }
  }
})

// ── Validate exam form ─────────────────────────────────────────────────────────
function validateExam(): boolean {
  examErrors.value = {}
  if (!examForm.value.title.trim()) {
    examErrors.value.title = 'Exam title is required.'
  }
  if (!examForm.value.duration_minutes || examForm.value.duration_minutes < 1) {
    examErrors.value.duration_minutes = 'Duration must be at least 1 minute.'
  }
  return Object.keys(examErrors.value).length === 0
}

// ── Save exam details ──────────────────────────────────────────────────────────
async function saveExamDetails() {
  if (!validateExam()) return

  savingExam.value = true
  examErrors.value = {}

  try {
    const payload = {
      title:            examForm.value.title.trim(),
      course_code:      examForm.value.course_code.trim(),
      description:      examForm.value.description.trim(),
      duration_minutes: Number(examForm.value.duration_minutes),
      start_time:       examForm.value.start_time || null,
      end_time:         examForm.value.end_time   || null,
      status:           examForm.value.status,
    }

    if (isEdit.value && activeExamId.value) {
      await examStore.updateExam(activeExamId.value, payload)
    } else {
      const id = await examStore.createExam(payload)
      savedExamId.value = id
    }

    examSaved.value   = true
    currentStep.value = 2
  } catch (err: any) {
    examErrors.value.general = err.response?.data?.error ?? 'Failed to save exam.'
  } finally {
    savingExam.value = false
  }
}

// ── Add blank question row ─────────────────────────────────────────────────────
function addQuestion() {
  questions.value.push(emptyQuestion())
  activeQuestionIdx.value = questions.value.length - 1
  addingQuestion.value = false
}

// ── Validate single question ───────────────────────────────────────────────────
function validateQuestion(q: DraftQuestion): string | null {
  if (!q.question_text.trim()) return 'Question text is required.'
  if (!q.option_a.trim()) return 'Option A is required.'
  if (!q.option_b.trim()) return 'Option B is required.'
  if (!q.option_c.trim()) return 'Option C is required.'
  if (!q.option_d.trim()) return 'Option D is required.'
  if (!q.correct_answer) return 'Correct answer is required.'
  return null
}

// ── Save a single question ─────────────────────────────────────────────────────
async function saveQuestion(idx: number) {
  const q = questions.value[idx]
  if (!q) return

  const err = validateQuestion(q)
  if (err) { q.error = err; return }

  if (!activeExamId.value) {
    q.error = 'Please save exam details first.'
    return
  }

  q.saving = true
  q.error  = undefined

  try {
    const payload = {
      question_text:  q.question_text.trim(),
      option_a:       q.option_a.trim(),
      option_b:       q.option_b.trim(),
      option_c:       q.option_c.trim(),
      option_d:       q.option_d.trim(),
      correct_answer: q.correct_answer.toUpperCase(),
      marks:          Number(q.marks),
    }

    if (q.id) {
      await examStore.updateQuestion(activeExamId.value, q.id, payload)
    } else {
      const newId = await examStore.addQuestion(activeExamId.value, payload)
      q.id = newId
    }

    q.saved = true
    activeQuestionIdx.value = null
  } catch (err: any) {
    q.error = err.response?.data?.error ?? 'Failed to save question.'
  } finally {
    q.saving = false
  }
}

// ── Delete a question ──────────────────────────────────────────────────────────
async function removeQuestion(idx: number) {
  const q = questions.value[idx]
  if (q && q.id && activeExamId.value) {
    try {
      await examStore.deleteQuestion(activeExamId.value, q.id)
    } catch {/* ignore */}
  }
  questions.value.splice(idx, 1)
  if (activeQuestionIdx.value === idx) activeQuestionIdx.value = null
}

// ── Step 3: publish ────────────────────────────────────────────────────────────
const publishing = ref(false)
const publishError = ref<string | null>(null)

async function publish(status: 'active' | 'draft') {
  if (!activeExamId.value) return
  publishing.value = true
  publishError.value = null
  try {
    await examStore.updateExamStatus(activeExamId.value, status)
    router.push('/lecturer')
  } catch (err: any) {
    publishError.value = err.response?.data?.error ?? 'Failed to publish exam.'
  } finally {
    publishing.value = false
  }
}

function goBack() {
  router.push('/lecturer')
}

// ── Summary computed ───────────────────────────────────────────────────────────
const totalMarks = computed(() =>
  questions.value.reduce((sum, q) => sum + Number(q.marks || 0), 0),
)

const savedQuestionsCount = computed(() =>
  questions.value.filter((q) => q.saved && q.id).length,
)
</script>

<template>
  <AppLayout :show-right-panel="false">
    <div class="create-exam-page">

      <!-- ── Page header ─────────────────────────────────────────────────── -->
      <div class="page-header">
        <button class="back-btn" @click="goBack">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="15 18 9 12 15 6"/>
          </svg>
          Back to Dashboard
        </button>
        <div class="page-title-group">
          <h1 class="page-title">{{ isEdit ? 'Edit Exam' : 'Create New Exam' }}</h1>
          <p class="page-sub">
            {{ isEdit ? 'Update exam details and manage questions.' : 'Build a new examination in 3 simple steps.' }}
          </p>
        </div>
      </div>

      <!-- ── Stepper ─────────────────────────────────────────────────────── -->
      <div class="stepper">
        <div
          v-for="step in [
            { n: 1, label: 'Exam Details' },
            { n: 2, label: 'Questions' },
            { n: 3, label: 'Review & Publish' },
          ]"
          :key="step.n"
          class="step"
          :class="{
            active:    currentStep === step.n,
            completed: currentStep > step.n,
          }"
          @click="currentStep > step.n || (step.n <= 2 && examSaved) ? (currentStep = step.n) : null"
        >
          <div class="step-circle">
            <svg
              v-if="currentStep > step.n"
              xmlns="http://www.w3.org/2000/svg"
              width="14"
              height="14"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="3"
              stroke-linecap="round"
              stroke-linejoin="round"
            >
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span v-else>{{ step.n }}</span>
          </div>
          <span class="step-label">{{ step.label }}</span>
          <div v-if="step.n < 3" class="step-connector" :class="{ filled: currentStep > step.n }" />
        </div>
      </div>

      <!-- ══════════════════════════════════════════════════════════════════ -->
      <!-- STEP 1 — Exam Details                                             -->
      <!-- ══════════════════════════════════════════════════════════════════ -->
      <div v-if="currentStep === 1" class="step-panel">
        <div class="panel-header">
          <div class="panel-icon blue">
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
              <polyline points="14 2 14 8 20 8"/>
              <line x1="16" y1="13" x2="8" y2="13"/>
              <line x1="16" y1="17" x2="8" y2="17"/>
            </svg>
          </div>
          <div>
            <h2 class="panel-title">Exam Details</h2>
            <p class="panel-sub">Fill in the basic information about this examination.</p>
          </div>
        </div>

        <!-- Global error -->
        <div v-if="examErrors.general" class="alert-error">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/>
            <line x1="12" y1="16" x2="12.01" y2="16"/>
          </svg>
          {{ examErrors.general }}
        </div>

        <form class="exam-form" @submit.prevent="saveExamDetails" novalidate>
          <div class="form-row">
            <!-- Title -->
            <div class="field full" :class="{ 'has-error': examErrors.title }">
              <label class="field-label" for="title">
                Exam Title <span class="required">*</span>
              </label>
              <input
                id="title"
                v-model="examForm.title"
                type="text"
                class="field-input"
                placeholder="e.g. Introduction to Database Systems — Final Exam"
                @input="delete examErrors.title"
              />
              <span v-if="examErrors.title" class="field-error">{{ examErrors.title }}</span>
            </div>

            <!-- Course Code -->
            <div class="field half">
              <label class="field-label" for="course-code">
                Course Code
                <span class="field-optional">(optional)</span>
              </label>
              <input
                id="course-code"
                v-model="examForm.course_code"
                type="text"
                class="field-input"
                placeholder="e.g. BIT2201"
              />
            </div>

            <!-- Duration -->
            <div class="field half" :class="{ 'has-error': examErrors.duration_minutes }">
              <label class="field-label" for="duration">
                Duration (minutes) <span class="required">*</span>
              </label>
              <div class="input-with-addon">
                <input
                  id="duration"
                  v-model.number="examForm.duration_minutes"
                  type="number"
                  min="1"
                  max="480"
                  class="field-input"
                  placeholder="60"
                  @input="delete examErrors.duration_minutes"
                />
                <span class="input-addon">min</span>
              </div>
              <span v-if="examErrors.duration_minutes" class="field-error">{{ examErrors.duration_minutes }}</span>
            </div>

            <!-- Description -->
            <div class="field full">
              <label class="field-label" for="description">
                Description / Instructions
                <span class="field-optional">(optional)</span>
              </label>
              <textarea
                id="description"
                v-model="examForm.description"
                class="field-textarea"
                rows="3"
                placeholder="Provide any instructions or context for students taking this exam…"
              />
            </div>

            <!-- Start Time -->
            <div class="field half">
              <label class="field-label" for="start-time">
                Start Date &amp; Time
                <span class="field-optional">(optional)</span>
              </label>
              <input
                id="start-time"
                v-model="examForm.start_time"
                type="datetime-local"
                class="field-input"
              />
            </div>

            <!-- End Time -->
            <div class="field half">
              <label class="field-label" for="end-time">
                End Date &amp; Time
                <span class="field-optional">(optional)</span>
              </label>
              <input
                id="end-time"
                v-model="examForm.end_time"
                type="datetime-local"
                class="field-input"
              />
            </div>

            <!-- Status -->
            <div class="field full">
              <label class="field-label">Initial Status</label>
              <div class="status-options">
                <label
                  v-for="opt in [
                    { val: 'draft',  label: 'Draft',  desc: 'Not visible to students yet',    color: '#f59e0b' },
                    { val: 'active', label: 'Active', desc: 'Students can take this exam now', color: '#22c55e' },
                  ]"
                  :key="opt.val"
                  class="status-option"
                  :class="{ selected: examForm.status === opt.val }"
                  @click="examForm.status = opt.val as any"
                >
                  <div class="so-radio">
                    <div v-if="examForm.status === opt.val" class="so-radio-dot" />
                  </div>
                  <div>
                    <div class="so-label" :style="{ color: examForm.status === opt.val ? opt.color : undefined }">
                      {{ opt.label }}
                    </div>
                    <div class="so-desc">{{ opt.desc }}</div>
                  </div>
                </label>
              </div>
            </div>
          </div>

          <div class="form-footer">
            <button type="button" class="btn-secondary" @click="goBack">Cancel</button>
            <button type="submit" class="btn-primary" :disabled="savingExam">
              <div v-if="savingExam" class="btn-spinner" />
              <svg v-else xmlns="http://www.w3.org/2000/svg" width="15" height="15" viewBox="0 0 24 24"
                fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="9 18 15 12 9 6"/>
              </svg>
              {{ savingExam ? 'Saving…' : 'Save & Continue' }}
            </button>
          </div>
        </form>
      </div>

      <!-- ══════════════════════════════════════════════════════════════════ -->
      <!-- STEP 2 — Questions                                                -->
      <!-- ══════════════════════════════════════════════════════════════════ -->
      <div v-if="currentStep === 2" class="step-panel">
        <div class="panel-header">
          <div class="panel-icon green">
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="10"/>
              <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/>
              <line x1="12" y1="17" x2="12.01" y2="17"/>
            </svg>
          </div>
          <div>
            <h2 class="panel-title">Exam Questions</h2>
            <p class="panel-sub">
              Add multiple-choice questions. All questions must have 4 options (A–D) and a correct answer.
            </p>
          </div>

          <div class="q-summary">
            <span class="q-count-badge">{{ questions.length }} question{{ questions.length !== 1 ? 's' : '' }}</span>
            <span class="q-marks-badge">{{ totalMarks }} total mark{{ totalMarks !== 1 ? 's' : '' }}</span>
          </div>
        </div>

        <!-- Question list -->
        <div class="question-list">
          <div
            v-for="(q, idx) in questions"
            :key="idx"
            class="question-item"
            :class="{ expanded: activeQuestionIdx === idx, saved: q.saved && activeQuestionIdx !== idx }"
          >
            <!-- ── Collapsed row ── -->
            <div
              class="q-row"
              @click="activeQuestionIdx = activeQuestionIdx === idx ? null : idx"
            >
              <div class="q-row-left">
                <span class="q-num">Q{{ idx + 1 }}</span>
                <span class="q-preview">
                  {{ q.question_text || 'Click to edit question…' }}
                </span>
              </div>
              <div class="q-row-right">
                <span
                  v-if="q.saved && q.id"
                  class="q-saved-badge"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" width="11" height="11" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                    <polyline points="20 6 9 17 4 12"/>
                  </svg>
                  Saved
                </span>
                <span class="q-marks-chip">{{ q.marks }}pt</span>
                <button
                  class="q-delete-btn"
                  title="Remove question"
                  @click.stop="removeQuestion(idx)"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                    fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <line x1="18" y1="6" x2="6" y2="18"/>
                    <line x1="6" y1="6" x2="18" y2="18"/>
                  </svg>
                </button>
                <svg
                  class="q-chevron"
                  :class="{ rotated: activeQuestionIdx === idx }"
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
                  <polyline points="6 9 12 15 18 9" />
                </svg>
              </div>
            </div>

            <!-- ── Expanded editor ── -->
            <Transition name="expand">
              <div v-if="activeQuestionIdx === idx" class="q-editor">
                <!-- Error -->
                <div v-if="q.error" class="q-error-alert">{{ q.error }}</div>

                <!-- Question text -->
                <div class="q-field full">
                  <label class="q-label">Question Text <span class="required">*</span></label>
                  <textarea
                    v-model="q.question_text"
                    class="q-textarea"
                    rows="3"
                    placeholder="Type the question here…"
                    @input="q.saved = false; q.error = undefined"
                  />
                </div>

                <!-- Options -->
                <div class="options-grid">
                  <div
                    v-for="opt in ['A', 'B', 'C', 'D']"
                    :key="opt"
                    class="option-field"
                    :class="{ 'is-correct': q.correct_answer === opt }"
                  >
                    <div class="option-label-row">
                      <span
                        class="option-letter"
                        :class="{ correct: q.correct_answer === opt }"
                      >{{ opt }}</span>
                      <label class="option-text-label">
                        Option {{ opt }} <span class="required">*</span>
                      </label>
                      <label class="correct-radio" :title="`Mark option ${opt} as correct answer`">
                        <input
                          type="radio"
                          :name="`correct-${idx}`"
                          :value="opt"
                          v-model="q.correct_answer"
                          @change="q.saved = false"
                        />
                        <span class="correct-radio-label">Correct</span>
                      </label>
                    </div>
                    <input
                      v-model="(q as any)[`option_${opt.toLowerCase()}`]"
                      type="text"
                      class="option-input"
                      :placeholder="`Enter option ${opt}`"
                      @input="q.saved = false; q.error = undefined"
                    />
                  </div>
                </div>

                <!-- Marks -->
                <div class="q-field marks-field">
                  <label class="q-label">Marks for this question</label>
                  <div class="marks-input-row">
                    <button
                      type="button"
                      class="marks-stepper"
                      @click="q.marks = Math.max(1, q.marks - 1); q.saved = false"
                    >−</button>
                    <input
                      v-model.number="q.marks"
                      type="number"
                      min="1"
                      max="20"
                      class="marks-input"
                      @input="q.saved = false"
                    />
                    <button
                      type="button"
                      class="marks-stepper"
                      @click="q.marks = Math.min(20, q.marks + 1); q.saved = false"
                    >+</button>
                  </div>
                </div>

                <!-- Save row -->
                <div class="q-save-row">
                  <button
                    type="button"
                    class="btn-q-cancel"
                    @click="activeQuestionIdx = null"
                  >
                    Collapse
                  </button>
                  <button
                    type="button"
                    class="btn-q-save"
                    :disabled="q.saving"
                    @click="saveQuestion(idx)"
                  >
                    <div v-if="q.saving" class="btn-spinner white" />
                    <svg v-else xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24"
                      fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/>
                      <polyline points="17 21 17 13 7 13 7 21"/>
                      <polyline points="7 3 7 8 15 8"/>
                    </svg>
                    {{ q.saving ? 'Saving…' : (q.id ? 'Update Question' : 'Save Question') }}
                  </button>
                </div>
              </div>
            </Transition>
          </div>
        </div>

        <!-- Add question button -->
        <button class="add-question-btn" @click="addQuestion">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"/>
            <line x1="12" y1="8" x2="12" y2="16"/>
            <line x1="8" y1="12" x2="16" y2="12"/>
          </svg>
          Add Question
        </button>

        <!-- Footer -->
        <div class="panel-footer">
          <button class="btn-secondary" @click="currentStep = 1">
            ← Back to Details
          </button>
          <button
            class="btn-primary"
            :disabled="savedQuestionsCount === 0"
            @click="currentStep = 3"
          >
            Review &amp; Publish →
          </button>
        </div>
      </div>

      <!-- ══════════════════════════════════════════════════════════════════ -->
      <!-- STEP 3 — Review & Publish                                         -->
      <!-- ══════════════════════════════════════════════════════════════════ -->
      <div v-if="currentStep === 3" class="step-panel">
        <div class="panel-header">
          <div class="panel-icon purple">
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
              <polyline points="22 4 12 14.01 9 11.01"/>
            </svg>
          </div>
          <div>
            <h2 class="panel-title">Review &amp; Publish</h2>
            <p class="panel-sub">Confirm all details before making the exam available to students.</p>
          </div>
        </div>

        <!-- Review card -->
        <div class="review-card">
          <div class="review-section">
            <h3 class="review-section-title">Exam Details</h3>
            <div class="review-grid">
              <div class="review-item">
                <span class="review-key">Title</span>
                <span class="review-val">{{ examForm.title }}</span>
              </div>
              <div class="review-item">
                <span class="review-key">Course Code</span>
                <span class="review-val">{{ examForm.course_code || '—' }}</span>
              </div>
              <div class="review-item">
                <span class="review-key">Duration</span>
                <span class="review-val">{{ examForm.duration_minutes }} minutes</span>
              </div>
              <div class="review-item">
                <span class="review-key">Status</span>
                <span class="review-val">{{ examForm.status }}</span>
              </div>
              <div v-if="examForm.description" class="review-item full">
                <span class="review-key">Description</span>
                <span class="review-val">{{ examForm.description }}</span>
              </div>
              <div v-if="examForm.start_time" class="review-item">
                <span class="review-key">Start Time</span>
                <span class="review-val">{{ examForm.start_time }}</span>
              </div>
              <div v-if="examForm.end_time" class="review-item">
                <span class="review-key">End Time</span>
                <span class="review-val">{{ examForm.end_time }}</span>
              </div>
            </div>
          </div>

          <div class="review-divider" />

          <div class="review-section">
            <h3 class="review-section-title">
              Questions
              <span class="review-count-badge">{{ savedQuestionsCount }}</span>
            </h3>
            <div class="review-questions">
              <div
                v-for="(q, idx) in questions.filter(q => q.saved)"
                :key="idx"
                class="review-q-row"
              >
                <span class="review-q-num">Q{{ idx + 1 }}</span>
                <span class="review-q-text">{{ q.question_text }}</span>
                <span class="review-q-answer">
                  Ans: <strong>{{ q.correct_answer }}</strong>
                </span>
                <span class="review-q-marks">{{ q.marks }}pt</span>
              </div>
            </div>

            <div class="review-totals">
              <div class="review-total-item">
                <span class="rt-label">Total Questions</span>
                <span class="rt-val">{{ savedQuestionsCount }}</span>
              </div>
              <div class="review-total-item">
                <span class="rt-label">Total Marks</span>
                <span class="rt-val">{{ totalMarks }}</span>
              </div>
              <div class="review-total-item">
                <span class="rt-label">Duration</span>
                <span class="rt-val">{{ examForm.duration_minutes }} min</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Publish error -->
        <div v-if="publishError" class="alert-error">
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/>
            <line x1="12" y1="16" x2="12.01" y2="16"/>
          </svg>
          {{ publishError }}
        </div>

        <!-- Publish actions -->
        <div class="publish-actions">
          <button class="btn-secondary" @click="currentStep = 2">← Edit Questions</button>
          <button
            class="btn-secondary"
            :disabled="publishing"
            @click="publish('draft')"
          >
            <div v-if="publishing" class="btn-spinner" />
            Save as Draft
          </button>
          <button
            class="btn-publish"
            :disabled="publishing || savedQuestionsCount === 0"
            @click="publish('active')"
          >
            <div v-if="publishing" class="btn-spinner white" />
            <svg v-else xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"
              fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <polygon points="5 3 19 12 5 21 5 3"/>
            </svg>
            Publish Exam
          </button>
        </div>
      </div>

    </div>
  </AppLayout>
</template>

<style scoped>
/* ── Page ───────────────────────────────────────────────────────────────────── */
.create-exam-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
  max-width: 860px;
}

/* ── Page header ────────────────────────────────────────────────────────────── */
.page-header {
  display: flex;
  align-items: flex-start;
  gap: 16px;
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

.page-title-group { flex: 1; }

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

/* ── Stepper ────────────────────────────────────────────────────────────────── */
.stepper {
  display: flex;
  align-items: center;
  background: #ffffff;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  padding: 16px 24px;
  gap: 0;
}

.step {
  display: flex;
  align-items: center;
  gap: 10px;
  position: relative;
  flex: 1;
  cursor: default;
}

.step.completed { cursor: pointer; }

.step-circle {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 2px solid #e5e7eb;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
  color: #9ca3af;
  background: #ffffff;
  flex-shrink: 0;
  transition: border-color 0.2s, background 0.2s, color 0.2s;
}

.step.active .step-circle {
  border-color: #1565c0;
  background: #1565c0;
  color: #ffffff;
}

.step.completed .step-circle {
  border-color: #22c55e;
  background: #22c55e;
  color: #ffffff;
}

.step-label {
  font-size: 13px;
  font-weight: 500;
  color: #9ca3af;
  white-space: nowrap;
  transition: color 0.2s;
}

.step.active .step-label { color: #1565c0; font-weight: 700; }
.step.completed .step-label { color: #16a34a; }

.step-connector {
  flex: 1;
  height: 2px;
  background: #e5e7eb;
  margin: 0 12px;
  transition: background 0.2s;
}

.step-connector.filled { background: #22c55e; }

/* ── Panel ──────────────────────────────────────────────────────────────────── */
.step-panel {
  background: #ffffff;
  border-radius: 14px;
  border: 1px solid #e5e7eb;
  padding: 28px 32px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.panel-header {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 28px;
}

.panel-icon {
  width: 44px;
  height: 44px;
  border-radius: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.panel-icon.blue   { background: #e8f0fe; color: #1565c0; }
.panel-icon.green  { background: #f0fdf4; color: #16a34a; }
.panel-icon.purple { background: #f5f3ff; color: #7c3aed; }

.panel-title {
  font-size: 18px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 4px;
  letter-spacing: -0.01em;
}

.panel-sub {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
  line-height: 1.5;
}

/* ── Alert ──────────────────────────────────────────────────────────────────── */
.alert-error {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px 14px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 8px;
  font-size: 13px;
  color: #c62828;
  margin-bottom: 20px;
  line-height: 1.4;
}

.alert-error svg { flex-shrink: 0; margin-top: 1px; }

/* ── Form ───────────────────────────────────────────────────────────────────── */
.exam-form { display: flex; flex-direction: column; gap: 0; }

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px 24px;
  margin-bottom: 24px;
}

.field { display: flex; flex-direction: column; gap: 6px; }
.field.full { grid-column: 1 / -1; }
.field.half { grid-column: span 1; }

.field-label {
  font-size: 13px;
  font-weight: 600;
  color: #374151;
  display: flex;
  align-items: center;
  gap: 5px;
}

.required { color: #ef4444; }

.field-optional {
  font-weight: 400;
  color: #9ca3af;
  font-size: 12px;
}

.field-input,
.field-textarea {
  width: 100%;
  padding: 10px 14px;
  border: 1.5px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  color: #1a1a2e;
  background: #fafafa;
  outline: none;
  transition: border-color 0.15s, background 0.15s, box-shadow 0.15s;
  box-sizing: border-box;
  font-family: inherit;
}

.field-input:focus,
.field-textarea:focus {
  border-color: #1565c0;
  background: #ffffff;
  box-shadow: 0 0 0 3px rgba(21, 101, 192, 0.1);
}

.has-error .field-input,
.has-error .field-textarea {
  border-color: #ef4444;
}

.field-textarea { resize: vertical; min-height: 80px; }

.field-error {
  font-size: 12px;
  color: #ef4444;
}

/* ── Input with addon ───────────────────────────────────────────────────────── */
.input-with-addon {
  position: relative;
  display: flex;
  align-items: center;
}

.input-with-addon .field-input {
  padding-right: 44px;
}

.input-addon {
  position: absolute;
  right: 12px;
  font-size: 12px;
  color: #9ca3af;
  pointer-events: none;
  font-weight: 600;
}

/* ── Status options ─────────────────────────────────────────────────────────── */
.status-options {
  display: flex;
  gap: 12px;
}

.status-option {
  flex: 1;
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 16px;
  border: 1.5px solid #e5e7eb;
  border-radius: 10px;
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s;
  background: #fafafa;
}

.status-option.selected {
  border-color: #1565c0;
  background: #f0f7ff;
}

.so-radio {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  border: 2px solid #d1d5db;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 2px;
  transition: border-color 0.15s;
}

.status-option.selected .so-radio {
  border-color: #1565c0;
}

.so-radio-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #1565c0;
}

.so-label {
  font-size: 13.5px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 2px;
  transition: color 0.15s;
}

.so-desc {
  font-size: 12px;
  color: #9ca3af;
}

/* ── Form footer ────────────────────────────────────────────────────────────── */
.form-footer {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 8px;
  border-top: 1px solid #f3f4f6;
}

/* ── Buttons ────────────────────────────────────────────────────────────────── */
.btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 22px;
  background: #1565c0;
  color: #ffffff;
  border: none;
  border-radius: 9px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, box-shadow 0.15s, transform 0.1s;
  letter-spacing: 0.01em;
}

.btn-primary:hover:not(:disabled) {
  background: #0d47a1;
  box-shadow: 0 4px 14px rgba(21, 101, 192, 0.3);
}

.btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }

.btn-secondary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  background: #f3f4f6;
  color: #374151;
  border: 1.5px solid #e5e7eb;
  border-radius: 9px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.15s;
}

.btn-secondary:hover:not(:disabled) { background: #e5e7eb; }
.btn-secondary:disabled { opacity: 0.6; cursor: not-allowed; }

.btn-publish {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 11px 26px;
  background: linear-gradient(135deg, #16a34a, #22c55e);
  color: #ffffff;
  border: none;
  border-radius: 9px;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.15s, box-shadow 0.15s, transform 0.1s;
  letter-spacing: 0.01em;
}

.btn-publish:hover:not(:disabled) {
  background: linear-gradient(135deg, #15803d, #16a34a);
  box-shadow: 0 4px 16px rgba(34, 197, 94, 0.35);
  transform: translateY(-1px);
}

.btn-publish:disabled { opacity: 0.6; cursor: not-allowed; }

.btn-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(0, 0, 0, 0.15);
  border-top-color: #374151;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  flex-shrink: 0;
}

.btn-spinner.white {
  border-color: rgba(255, 255, 255, 0.35);
  border-top-color: #ffffff;
}

@keyframes spin { to { transform: rotate(360deg); } }

/* ── Question list ──────────────────────────────────────────────────────────── */
.panel-header .q-summary {
  margin-left: auto;
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.q-count-badge,
.q-marks-badge {
  font-size: 12px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 20px;
  white-space: nowrap;
}

.q-count-badge {
  background: #e8f0fe;
  color: #1565c0;
}

.q-marks-badge {
  background: #f0fdf4;
  color: #16a34a;
}

.question-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
}

.question-item {
  border: 1.5px solid #e5e7eb;
  border-radius: 10px;
  overflow: hidden;
  transition: border-color 0.15s;
  background: #ffffff;
}

.question-item.expanded { border-color: #1565c0; }
.question-item.saved { border-color: #bbf7d0; }

.q-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 13px 16px;
  cursor: pointer;
  user-select: none;
  transition: background 0.12s;
}

.q-row:hover { background: #f9fafb; }

.q-row-left {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
  min-width: 0;
}

.q-num {
  font-size: 12px;
  font-weight: 700;
  color: #ffffff;
  background: #1565c0;
  padding: 3px 8px;
  border-radius: 5px;
  flex-shrink: 0;
}

.q-preview {
  font-size: 13.5px;
  color: #374151;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.q-row-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.q-saved-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  font-weight: 600;
  color: #16a34a;
  background: #f0fdf4;
  padding: 3px 8px;
  border-radius: 20px;
}

.q-marks-chip {
  font-size: 11px;
  font-weight: 700;
  color: #6b7280;
  background: #f3f4f6;
  padding: 3px 8px;
  border-radius: 20px;
}

.q-delete-btn {
  width: 26px;
  height: 26px;
  border-radius: 6px;
  background: transparent;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  transition: background 0.12s, color 0.12s;
  padding: 0;
}

.q-delete-btn:hover {
  background: #fef2f2;
  color: #dc2626;
}

.q-chevron {
  color: #9ca3af;
  transition: transform 0.2s;
  flex-shrink: 0;
}

.q-chevron.rotated { transform: rotate(180deg); }

/* ── Question editor ────────────────────────────────────────────────────────── */
.q-editor {
  padding: 20px 20px 16px;
  border-top: 1px solid #e8f0fe;
  background: #fafbff;
}

.q-error-alert {
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 8px;
  padding: 10px 14px;
  font-size: 13px;
  color: #c62828;
  margin-bottom: 16px;
}

.q-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 16px;
}

.q-field.full { grid-column: 1 / -1; }

.q-label {
  font-size: 13px;
  font-weight: 600;
  color: #374151;
}

.q-textarea {
  width: 100%;
  padding: 10px 14px;
  border: 1.5px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  color: #1a1a2e;
  background: #ffffff;
  outline: none;
  resize: vertical;
  min-height: 80px;
  transition: border-color 0.15s, box-shadow 0.15s;
  box-sizing: border-box;
  font-family: inherit;
  line-height: 1.5;
}

.q-textarea:focus {
  border-color: #1565c0;
  box-shadow: 0 0 0 3px rgba(21, 101, 192, 0.1);
}

/* ── Options grid ───────────────────────────────────────────────────────────── */
.options-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 16px;
}

.option-field {
  border: 1.5px solid #e5e7eb;
  border-radius: 9px;
  padding: 12px 14px;
  background: #ffffff;
  transition: border-color 0.15s, background 0.15s;
}

.option-field.is-correct {
  border-color: #22c55e;
  background: #f0fdf4;
}

.option-label-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.option-letter {
  width: 24px;
  height: 24px;
  border-radius: 6px;
  background: #f3f4f6;
  color: #6b7280;
  font-size: 12px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background 0.15s, color 0.15s;
}

.option-letter.correct {
  background: #22c55e;
  color: #ffffff;
}

.option-text-label {
  font-size: 12px;
  font-weight: 600;
  color: #6b7280;
  flex: 1;
}

.correct-radio {
  display: flex;
  align-items: center;
  gap: 5px;
  cursor: pointer;
  margin-left: auto;
}

.correct-radio input[type="radio"] {
  width: 14px;
  height: 14px;
  accent-color: #22c55e;
  cursor: pointer;
}

.correct-radio-label {
  font-size: 11px;
  font-weight: 600;
  color: #6b7280;
}

.option-input {
  width: 100%;
  padding: 8px 12px;
  border: 1.5px solid #e5e7eb;
  border-radius: 7px;
  font-size: 13.5px;
  color: #1a1a2e;
  background: #fafafa;
  outline: none;
  transition: border-color 0.15s, background 0.15s;
  box-sizing: border-box;
  font-family: inherit;
}

.option-input:focus {
  border-color: #1565c0;
  background: #ffffff;
}

/* ── Marks stepper ──────────────────────────────────────────────────────────── */
.marks-field { margin-bottom: 18px; }

.marks-input-row {
  display: flex;
  align-items: center;
  gap: 8px;
  width: fit-content;
}

.marks-stepper {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  border: 1.5px solid #e5e7eb;
  background: #f3f4f6;
  color: #374151;
  font-size: 18px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.12s, border-color 0.12s;
  line-height: 1;
  padding: 0;
}

.marks-stepper:hover {
  background: #e5e7eb;
  border-color: #d1d5db;
}

.marks-input {
  width: 60px;
  height: 34px;
  text-align: center;
  border: 1.5px solid #e5e7eb;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 700;
  color: #1a1a2e;
  background: #ffffff;
  outline: none;
  transition: border-color 0.15s;
  font-family: inherit;
}

.marks-input:focus {
  border-color: #1565c0;
  box-shadow: 0 0 0 3px rgba(21, 101, 192, 0.1);
}

/* ── Save row ───────────────────────────────────────────────────────────────── */
.q-save-row {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  padding-top: 12px;
  border-top: 1px solid #e8eaed;
}

.btn-q-cancel {
  padding: 8px 16px;
  background: transparent;
  border: 1.5px solid #e5e7eb;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: background 0.12s;
}

.btn-q-cancel:hover { background: #f3f4f6; }

.btn-q-save {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 9px 20px;
  background: #1565c0;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, box-shadow 0.15s;
}

.btn-q-save:hover:not(:disabled) {
  background: #0d47a1;
  box-shadow: 0 3px 10px rgba(21, 101, 192, 0.3);
}

.btn-q-save:disabled { opacity: 0.6; cursor: not-allowed; }

/* ── Add question button ────────────────────────────────────────────────────── */
.add-question-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  width: 100%;
  padding: 14px;
  border: 2px dashed #c5d8f8;
  border-radius: 10px;
  background: transparent;
  color: #1565c0;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s, border-color 0.15s;
  margin-bottom: 20px;
}

.add-question-btn:hover {
  background: #e8f0fe;
  border-color: #1565c0;
}

/* ── Panel footer ───────────────────────────────────────────────────────────── */
.panel-footer {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 20px;
  border-top: 1px solid #f3f4f6;
  margin-top: 8px;
}

/* ── Expand transition ──────────────────────────────────────────────────────── */
.expand-enter-active,
.expand-leave-active {
  transition: max-height 0.25s ease, opacity 0.2s ease;
  max-height: 800px;
  overflow: hidden;
}

.expand-enter-from,
.expand-leave-to {
  max-height: 0;
  opacity: 0;
}

/* ── Review card ────────────────────────────────────────────────────────────── */
.review-card {
  background: #f8fafc;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 24px;
}

.review-section {
  padding: 22px 26px;
}

.review-divider {
  height: 1px;
  background: #e5e7eb;
}

.review-section-title {
  font-size: 14px;
  font-weight: 700;
  color: #374151;
  margin: 0 0 16px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.review-count-badge {
  font-size: 12px;
  font-weight: 700;
  background: #e8f0fe;
  color: #1565c0;
  padding: 3px 9px;
  border-radius: 20px;
}

/* ── Review grid ────────────────────────────────────────────────────────────── */
.review-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px 24px;
}

.review-item {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.review-item.full {
  grid-column: 1 / -1;
}

.review-key {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #9ca3af;
}

.review-val {
  font-size: 14px;
  color: #1a1a2e;
  font-weight: 500;
  text-transform: capitalize;
}

/* ── Review questions list ──────────────────────────────────────────────────── */
.review-questions {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 16px;
}

.review-q-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 14px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
}

.review-q-num {
  font-size: 11px;
  font-weight: 700;
  color: #ffffff;
  background: #1565c0;
  padding: 2px 7px;
  border-radius: 4px;
  flex-shrink: 0;
}

.review-q-text {
  flex: 1;
  font-size: 13px;
  color: #374151;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.review-q-answer {
  font-size: 12px;
  color: #6b7280;
  flex-shrink: 0;
}

.review-q-answer strong {
  color: #16a34a;
}

.review-q-marks {
  font-size: 11px;
  font-weight: 700;
  color: #6b7280;
  background: #f3f4f6;
  padding: 2px 7px;
  border-radius: 4px;
  flex-shrink: 0;
}

/* ── Review totals ──────────────────────────────────────────────────────────── */
.review-totals {
  display: flex;
  gap: 16px;
  padding: 14px 16px;
  background: #e8f0fe;
  border-radius: 10px;
}

.review-total-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
  text-align: center;
}

.rt-label {
  font-size: 11px;
  font-weight: 600;
  color: #6b7280;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.rt-val {
  font-size: 20px;
  font-weight: 800;
  color: #1565c0;
}

/* ── Publish actions ────────────────────────────────────────────────────────── */
.publish-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
}

/* ── Responsive ─────────────────────────────────────────────────────────────── */
@media (max-width: 700px) {
  .form-row {
    grid-template-columns: 1fr;
  }

  .field.half {
    grid-column: 1 / -1;
  }

  .options-grid {
    grid-template-columns: 1fr;
  }

  .status-options {
    flex-direction: column;
  }

  .publish-actions {
    flex-wrap: wrap;
  }

  .stepper {
    padding: 12px 16px;
  }

  .step-label {
    display: none;
  }
}
</style>
