<script setup lang="ts">
import { ref, computed } from 'vue'

// ── Calendar logic ─────────────────────────────────────────────────────────────
const today = new Date()
const currentYear = ref(today.getFullYear())
const currentMonth = ref(today.getMonth()) // 0-indexed

const MONTH_NAMES = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
]
const DAY_NAMES = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

const monthLabel = computed(() => `${MONTH_NAMES[currentMonth.value]} ${currentYear.value}`)

function prevMonth() {
  if (currentMonth.value === 0) {
    currentMonth.value = 11
    currentYear.value--
  } else {
    currentMonth.value--
  }
}

function nextMonth() {
  if (currentMonth.value === 11) {
    currentMonth.value = 0
    currentYear.value++
  } else {
    currentMonth.value++
  }
}

// Returns an array of 6 weeks × 7 days (null = padding day from prev/next month)
interface CalDay {
  day: number
  isToday: boolean
  isCurrentMonth: boolean
  isWeekend: boolean
}

const calendarGrid = computed((): (CalDay | null)[][] => {
  const year  = currentYear.value
  const month = currentMonth.value

  const firstDay  = new Date(year, month, 1)
  const lastDay   = new Date(year, month + 1, 0)
  const totalDays = lastDay.getDate()

  // Monday = 0 … Sunday = 6
  let startDow = firstDay.getDay() - 1
  if (startDow < 0) startDow = 6

  const cells: (CalDay | null)[] = []

  // Padding before
  for (let i = 0; i < startDow; i++) cells.push(null)

  // Days
  for (let d = 1; d <= totalDays; d++) {
    const dow = (startDow + d - 1) % 7 // 0=Mon … 6=Sun
    cells.push({
      day: d,
      isToday:
        d === today.getDate() &&
        month === today.getMonth() &&
        year === today.getFullYear(),
      isCurrentMonth: true,
      isWeekend: dow >= 5, // Sat or Sun
    })
  }

  // Pad end to complete last row
  while (cells.length % 7 !== 0) cells.push(null)

  // Split into weeks
  const weeks: (CalDay | null)[][] = []
  for (let i = 0; i < cells.length; i += 7) weeks.push(cells.slice(i, i + 7))

  return weeks
})

// ── Placeholder lectures ───────────────────────────────────────────────────────
// In production this would come from a backend call
const todaysLectures = ref<{ time: string; title: string; room: string }[]>([])
</script>

<template>
  <aside class="right-panel">
    <!-- ── Calendar ─────────────────────────────────────────────────────────── -->
    <div class="widget calendar-widget">
      <div class="calendar-header">
        <span class="calendar-month">{{ monthLabel }}</span>
        <div class="calendar-nav">
          <button class="nav-arrow" @click="prevMonth" aria-label="Previous month">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="14"
              height="14"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
              stroke-linecap="round"
              stroke-linejoin="round"
            >
              <polyline points="15 18 9 12 15 6" />
            </svg>
          </button>
          <button class="nav-arrow" @click="nextMonth" aria-label="Next month">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              width="14"
              height="14"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
              stroke-linecap="round"
              stroke-linejoin="round"
            >
              <polyline points="9 18 15 12 9 6" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Day labels -->
      <div class="cal-grid">
        <div
          v-for="name in DAY_NAMES"
          :key="name"
          class="cal-day-name"
          :class="{ weekend: name === 'Sat' || name === 'Sun' }"
        >
          {{ name }}
        </div>

        <!-- Calendar days -->
        <template v-for="(week, wi) in calendarGrid" :key="wi">
          <div
            v-for="(cell, di) in week"
            :key="di"
            class="cal-cell"
            :class="{
              'is-today': cell?.isToday,
              'is-weekend': cell?.isWeekend,
              'is-empty': !cell,
            }"
          >
            <span v-if="cell" class="cal-day-num">{{ cell.day }}</span>
          </div>
        </template>
      </div>
    </div>

    <!-- ── Today's Lectures ───────────────────────────────────────────────────── -->
    <div class="widget lectures-widget">
      <h3 class="widget-title">Today's Lectures</h3>

      <div v-if="todaysLectures.length === 0" class="lectures-empty">
        <div class="lectures-empty-icon">
          <svg
            xmlns="http://www.w3.org/2000/svg"
            width="48"
            height="48"
            viewBox="0 0 24 24"
            fill="none"
            stroke="#d0d5dd"
            stroke-width="1.2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <rect x="3" y="4" width="18" height="18" rx="2" ry="2" />
            <line x1="16" y1="2" x2="16" y2="6" />
            <line x1="8" y1="2" x2="8" y2="6" />
            <line x1="3" y1="10" x2="21" y2="10" />
          </svg>
        </div>
        <p class="lectures-empty-text">You have no upcoming Lectures</p>
      </div>

      <ul v-else class="lectures-list">
        <li v-for="lec in todaysLectures" :key="lec.time" class="lecture-item">
          <div class="lecture-time">{{ lec.time }}</div>
          <div class="lecture-info">
            <div class="lecture-title">{{ lec.title }}</div>
            <div class="lecture-room">{{ lec.room }}</div>
          </div>
        </li>
      </ul>
    </div>
  </aside>
</template>

<style scoped>
.right-panel {
  width: 280px;
  min-width: 280px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 20px 16px;
  overflow-y: auto;
}

/* ── Widget shell ───────────────────────────────────────────────────────────── */
.widget {
  background: #ffffff;
  border-radius: 10px;
  border: 1px solid #eeeeee;
  overflow: hidden;
}

/* ── Calendar ───────────────────────────────────────────────────────────────── */
.calendar-widget {
  padding: 16px;
}

.calendar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.calendar-month {
  font-size: 15px;
  font-weight: 700;
  color: #1565c0;
  letter-spacing: 0.01em;
}

.calendar-nav {
  display: flex;
  gap: 4px;
}

.nav-arrow {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  border: 1px solid #e8e8e8;
  color: #5f6368;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
  padding: 0;
}

.nav-arrow:hover {
  background: #e8f0fe;
  color: #1565c0;
  border-color: #c5d8f8;
}

/* ── Grid ───────────────────────────────────────────────────────────────────── */
.cal-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 2px 0;
}

.cal-day-name {
  text-align: center;
  font-size: 11px;
  font-weight: 600;
  color: #757575;
  padding: 4px 0 8px;
  letter-spacing: 0.03em;
}

.cal-day-name.weekend {
  color: #bdbdbd;
}

.cal-cell {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 32px;
}

.cal-cell.is-empty {
  pointer-events: none;
}

.cal-day-num {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 6px;
  font-size: 13px;
  color: #424242;
  transition: background 0.12s, color 0.12s;
  cursor: default;
}

.cal-cell:not(.is-empty):not(.is-today):hover .cal-day-num {
  background: #f1f3f4;
  color: #1565c0;
}

.cal-cell.is-today .cal-day-num {
  border: 2px solid #1565c0;
  color: #1565c0;
  font-weight: 700;
  background: #e8f0fe;
}

.cal-cell.is-weekend .cal-day-num {
  color: #bdbdbd;
}

.cal-cell.is-today.is-weekend .cal-day-num {
  color: #1565c0;
}

/* ── Today's Lectures ───────────────────────────────────────────────────────── */
.lectures-widget {
  padding: 16px;
}

.widget-title {
  font-size: 15px;
  font-weight: 700;
  color: #1565c0;
  margin: 0 0 16px;
  letter-spacing: 0.01em;
}

.lectures-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px 8px 8px;
  gap: 12px;
}

.lectures-empty-icon {
  display: flex;
  align-items: center;
  justify-content: center;
}

.lectures-empty-text {
  font-size: 13px;
  color: #9e9e9e;
  text-align: center;
  line-height: 1.5;
}

/* ── Lecture items (when populated) ────────────────────────────────────────── */
.lectures-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.lecture-item {
  display: flex;
  gap: 10px;
  padding: 10px 12px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 3px solid #1565c0;
}

.lecture-time {
  font-size: 11px;
  font-weight: 700;
  color: #1565c0;
  white-space: nowrap;
  padding-top: 1px;
  min-width: 44px;
}

.lecture-info {
  flex: 1;
  min-width: 0;
}

.lecture-title {
  font-size: 12px;
  font-weight: 600;
  color: #212121;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.lecture-room {
  font-size: 11px;
  color: #757575;
  margin-top: 2px;
}
</style>
