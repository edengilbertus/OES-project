import { defineStore } from 'pinia'
import axios from 'axios'

export interface Question {
  id: number
  exam_id: number
  question_text: string
  option_a: string
  option_b: string
  option_c: string
  option_d: string
  correct_answer?: string // only visible to lecturers/admins
  marks: number
}

export interface Exam {
  id: number
  title: string
  course_code: string
  description: string
  duration_minutes: number
  created_by: number
  creator_name?: string
  start_time: string | null
  end_time: string | null
  status: 'draft' | 'active' | 'closed'
  created_at: string
  questions?: Question[]
}

export interface ExamResult {
  id: number
  student_id: number
  exam_id: number
  started_at: string
  submitted_at: string
  score: number
  status: string
  // joined fields
  title: string
  course_code: string
  duration_minutes: number
  // lecturer view extras
  name?: string
  reg_number?: string
  email?: string
  flag_count?: number
}

export interface SubmitPayload {
  answers: Record<string, string> // { [question_id]: "A"|"B"|"C"|"D" }
}

export interface SubmitResult {
  score: number
  earned_marks: number
  total_marks: number
  message: string
}

interface ExamState {
  exams: Exam[]
  currentExam: Exam | null
  results: ExamResult[]
  examResults: ExamResult[] // results for a specific exam (lecturer view)
  loading: boolean
  error: string | null
  sessionId: number | null
}

export const useExamStore = defineStore('exam', {
  state: (): ExamState => ({
    exams: [],
    currentExam: null,
    results: [],
    examResults: [],
    loading: false,
    error: null,
    sessionId: null,
  }),

  getters: {
    activeExams: (state): Exam[] => state.exams.filter((e) => e.status === 'active'),
    draftExams: (state): Exam[] => state.exams.filter((e) => e.status === 'draft'),
    closedExams: (state): Exam[] => state.exams.filter((e) => e.status === 'closed'),

    getExamById:
      (state) =>
      (id: number): Exam | undefined =>
        state.exams.find((e) => e.id === id),

    totalQuestions: (state): number => state.currentExam?.questions?.length ?? 0,

    totalMarks: (state): number =>
      state.currentExam?.questions?.reduce((sum, q) => sum + q.marks, 0) ?? 0,
  },

  actions: {
    // ── Fetch all exams (role-aware on backend) ───────────────────────────────
    async fetchExams(): Promise<void> {
      this.loading = true
      this.error = null
      try {
        const { data } = await axios.get<Exam[]>('/api/exams')
        this.exams = data
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to load exams.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Fetch single exam with questions ──────────────────────────────────────
    async fetchExam(id: number): Promise<Exam> {
      this.loading = true
      this.error = null
      try {
        const { data } = await axios.get<Exam>(`/api/exams/${id}`)
        this.currentExam = data
        return data
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to load exam.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Create a new exam (lecturer/admin) ────────────────────────────────────
    async createExam(payload: {
      title: string
      course_code?: string
      description?: string
      duration_minutes: number
      start_time?: string | null
      end_time?: string | null
      status?: string
    }): Promise<number> {
      this.loading = true
      this.error = null
      try {
        const { data } = await axios.post<{ id: number; message: string }>('/api/exams', payload)
        await this.fetchExams()
        return data.id
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to create exam.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Update an exam ────────────────────────────────────────────────────────
    async updateExam(
      id: number,
      payload: Partial<{
        title: string
        course_code: string
        description: string
        duration_minutes: number
        start_time: string | null
        end_time: string | null
        status: string
      }>,
    ): Promise<void> {
      this.loading = true
      this.error = null
      try {
        await axios.put(`/api/exams/${id}`, payload)
        await this.fetchExams()
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to update exam.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Delete an exam ────────────────────────────────────────────────────────
    async deleteExam(id: number): Promise<void> {
      this.loading = true
      this.error = null
      try {
        await axios.delete(`/api/exams/${id}`)
        this.exams = this.exams.filter((e) => e.id !== id)
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to delete exam.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Update exam status ────────────────────────────────────────────────────
    async updateExamStatus(id: number, status: 'draft' | 'active' | 'closed'): Promise<void> {
      this.loading = true
      this.error = null
      try {
        await axios.put(`/api/exams/${id}/status`, { status })
        const exam = this.exams.find((e) => e.id === id)
        if (exam) exam.status = status
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to update exam status.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Add a question ────────────────────────────────────────────────────────
    async addQuestion(
      examId: number,
      payload: {
        question_text: string
        option_a: string
        option_b: string
        option_c: string
        option_d: string
        correct_answer: string
        marks?: number
      },
    ): Promise<number> {
      this.loading = true
      this.error = null
      try {
        const { data } = await axios.post<{ id: number; message: string }>(
          `/api/exams/${examId}/questions`,
          payload,
        )
        // Refresh the current exam if it's the one being edited
        if (this.currentExam?.id === examId) {
          await this.fetchExam(examId)
        }
        return data.id
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to add question.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Update a question ─────────────────────────────────────────────────────
    async updateQuestion(
      examId: number,
      questionId: number,
      payload: Partial<Question>,
    ): Promise<void> {
      this.loading = true
      this.error = null
      try {
        await axios.put(`/api/exams/${examId}/questions/${questionId}`, payload)
        if (this.currentExam?.id === examId) {
          await this.fetchExam(examId)
        }
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to update question.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Delete a question ─────────────────────────────────────────────────────
    async deleteQuestion(examId: number, questionId: number): Promise<void> {
      this.loading = true
      this.error = null
      try {
        await axios.delete(`/api/exams/${examId}/questions/${questionId}`)
        if (this.currentExam?.questions) {
          this.currentExam.questions = this.currentExam.questions.filter(
            (q) => q.id !== questionId,
          )
        }
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to delete question.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Start an exam (student) ───────────────────────────────────────────────
    async startExam(examId: number): Promise<number> {
      this.loading = true
      this.error = null
      try {
        const { data } = await axios.post<{ session_id: number; message: string }>(
          `/api/exams/${examId}/start`,
        )
        this.sessionId = data.session_id
        return data.session_id
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to start exam.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Submit exam answers (student) ─────────────────────────────────────────
    async submitExam(examId: number, answers: Record<string, string>): Promise<SubmitResult> {
      this.loading = true
      this.error = null
      try {
        const { data } = await axios.post<SubmitResult>(`/api/exams/${examId}/submit`, {
          answers,
        })
        this.sessionId = null
        return data
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to submit exam.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Fetch student's own results ───────────────────────────────────────────
    async fetchResults(): Promise<void> {
      this.loading = true
      this.error = null
      try {
        const { data } = await axios.get<ExamResult[]>('/api/results')
        this.results = data
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to load results.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Fetch results for a specific exam (lecturer/admin) ────────────────────
    async fetchExamResults(examId: number): Promise<void> {
      this.loading = true
      this.error = null
      try {
        const { data } = await axios.get<ExamResult[]>(`/api/exams/${examId}/results`)
        this.examResults = data
      } catch (err: any) {
        this.error = err.response?.data?.error ?? 'Failed to load exam results.'
        throw err
      } finally {
        this.loading = false
      }
    },

    // ── Clear current exam state ──────────────────────────────────────────────
    clearCurrentExam() {
      this.currentExam = null
      this.sessionId = null
      this.error = null
    },
  },
})
