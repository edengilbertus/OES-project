<script setup lang="ts">
import AppSidebar from './AppSidebar.vue'
import AppHeader from './AppHeader.vue'
import RightPanel from './RightPanel.vue'

interface Props {
  showRightPanel?: boolean
}

withDefaults(defineProps<Props>(), {
  showRightPanel: true,
})
</script>

<template>
  <div class="app-shell">
    <!-- Left Sidebar -->
    <AppSidebar />

    <!-- Main area: header + content + optional right panel -->
    <div class="app-main">
      <!-- Sticky top header -->
      <AppHeader />

      <!-- Content row -->
      <div class="content-row">
        <!-- Page content -->
        <main class="page-content">
          <slot />
        </main>

        <!-- Right panel -->
        <aside v-if="showRightPanel" class="right-panel-wrapper">
          <slot name="right-panel">
            <RightPanel />
          </slot>
        </aside>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* ── Shell ────────────────────────────────────────────────────────────────── */
.app-shell {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: #f0f2f5;
}

/* ── Main column ──────────────────────────────────────────────────────────── */
.app-main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* ── Content row (page + right panel) ────────────────────────────────────── */
.content-row {
  flex: 1;
  display: flex;
  overflow: hidden;
}

/* ── Page content ─────────────────────────────────────────────────────────── */
.page-content {
  flex: 1;
  min-width: 0;
  overflow-y: auto;
  padding: 24px;
}

/* ── Right panel ──────────────────────────────────────────────────────────── */
.right-panel-wrapper {
  width: 280px;
  min-width: 280px;
  flex-shrink: 0;
  overflow-y: auto;
  background: #f0f2f5;
  border-left: 1px solid #e8eaed;
  padding: 16px;
}

/* ── Responsive: hide right panel on smaller screens ─────────────────────── */
@media (max-width: 1200px) {
  .right-panel-wrapper {
    display: none;
  }
}

@media (max-width: 768px) {
  .app-shell {
    /* On mobile the sidebar could be hidden — future enhancement */
    overflow: auto;
  }
}
</style>
