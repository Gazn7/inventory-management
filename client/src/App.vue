<template>
  <div
    class="app"
    :class="{ 'sidebar-collapsed': isCollapsed, 'drawer-open': isDrawerOpen }"
  >
    <!-- Dark left sidebar: sticky on desktop, off-canvas drawer on mobile (<=900px) -->
    <aside id="app-sidebar" class="sidebar" :aria-label="t('nav.mainNavigation')">
      <div class="sidebar-brand">
        <span class="brand-mark" aria-hidden="true">
          <!-- Isometric cube glyph -->
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 2.75l8.25 4.6v9.3L12 21.25l-8.25-4.6v-9.3z" />
            <path d="M3.75 7.35L12 12l8.25-4.65" />
            <path d="M12 12v9.25" />
          </svg>
        </span>
        <div class="brand-text">
          <span class="brand-name">{{ t('nav.companyName') }}</span>
          <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
        </div>
      </div>

      <nav class="sidebar-nav">
        <div class="nav-section-label">{{ t('nav.workspace') }}</div>
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ active: isActive(item.path) }"
          :title="isCollapsed ? t(item.labelKey) : null"
          :aria-label="t(item.labelKey)"
        >
          <svg class="nav-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path v-for="d in item.icon" :key="d" :d="d" />
          </svg>
          <span class="nav-label">{{ t(item.labelKey) }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <button
          type="button"
          class="nav-item collapse-toggle"
          :aria-expanded="!isCollapsed"
          aria-controls="app-sidebar"
          :title="isCollapsed ? t('nav.expand') : t('nav.collapse')"
          :aria-label="isCollapsed ? t('nav.expand') : t('nav.collapse')"
          @click="toggleCollapsed"
        >
          <svg class="nav-icon collapse-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M11 17l-5-5 5-5" />
            <path d="M18 17l-5-5 5-5" />
          </svg>
          <span class="nav-label">{{ t('nav.collapse') }}</span>
        </button>
      </div>
    </aside>

    <!-- Dim overlay behind the mobile drawer; click closes it -->
    <transition name="overlay-fade">
      <div
        v-if="isDrawerOpen"
        class="sidebar-overlay"
        aria-hidden="true"
        @click="closeDrawer"
      ></div>
    </transition>

    <div class="app-body">
      <header class="topbar">
        <button
          type="button"
          class="topbar-menu-btn"
          aria-controls="app-sidebar"
          :aria-expanded="isDrawerOpen"
          :aria-label="isDrawerOpen ? t('nav.closeMenu') : t('nav.openMenu')"
          @click="toggleDrawer"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M4 6h16" />
            <path d="M4 12h16" />
            <path d="M4 18h16" />
          </svg>
        </button>

        <nav class="breadcrumb" aria-label="Breadcrumb">
          <span class="breadcrumb-root">{{ t('nav.companyName') }}</span>
          <span class="breadcrumb-sep" aria-hidden="true">/</span>
          <span class="breadcrumb-current" aria-current="page">{{ currentPageLabel }}</span>
        </nav>

        <div class="topbar-actions">
          <LanguageSwitcher />
          <ProfileMenu
            @show-profile-details="showProfileDetails = true"
            @show-tasks="showTasks = true"
          />
        </div>
      </header>

      <FilterBar />

      <main class="main-content">
        <div class="content-inner">
          <router-view v-slot="{ Component }">
            <transition name="page" mode="out-in">
              <component :is="Component" :key="$route.path" />
            </transition>
          </router-view>
        </div>
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'

// localStorage key for the persisted desktop sidebar collapsed state
const SIDEBAR_COLLAPSED_KEY = 'ims.sidebarCollapsed'

// Sidebar navigation. `icon` is a list of SVG path strings drawn on a 24x24 grid
// (stroke-only, currentColor). Paths within one icon are unique, so they double as v-for keys.
const NAV_ITEMS = [
  {
    path: '/',
    labelKey: 'nav.overview',
    icon: [
      'M5 4h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z',
      'M15 4h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1h-4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z',
      'M5 14h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1z',
      'M15 14h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1h-4a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1z'
    ]
  },
  {
    path: '/inventory',
    labelKey: 'nav.inventory',
    icon: [
      'M20.5 7.5L12 3 3.5 7.5 12 12z',
      'M3.5 7.5v9L12 21l8.5-4.5v-9',
      'M12 12v9'
    ]
  },
  {
    path: '/orders',
    labelKey: 'nav.orders',
    icon: [
      'M9 3.5h6a1 1 0 0 1 1 1V6H8V4.5a1 1 0 0 1 1-1z',
      'M8 5H6.5A1.5 1.5 0 0 0 5 6.5v13A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5v-13A1.5 1.5 0 0 0 17.5 5H16',
      'M9 11h6',
      'M9 15h4'
    ]
  },
  {
    path: '/spending',
    labelKey: 'nav.finance',
    icon: [
      'M12 3v18',
      'M16.5 7.5C16.5 5.6 14.5 4.5 12 4.5S7.5 5.6 7.5 7.5 9.5 10.3 12 11s4.5 1.6 4.5 3.5-2 3-4.5 3-4.5-1.1-4.5-3'
    ]
  },
  {
    path: '/demand',
    labelKey: 'nav.demandForecast',
    icon: [
      'M3 17l6-6 4 4 8-8',
      'M15 7h6v6'
    ]
  },
  {
    path: '/restocking',
    labelKey: 'nav.restocking',
    icon: [
      'M20 11a8 8 0 0 0-14.9-4',
      'M4 3v4h4',
      'M4 13a8 8 0 0 0 14.9 4',
      'M20 21v-4h-4'
    ]
  },
  {
    path: '/reports',
    labelKey: 'nav.reports',
    icon: [
      'M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z',
      'M14 3v5h5',
      'M9 17v-3',
      'M12 17v-6',
      'M15 17v-2'
    ]
  }
]

// Read the persisted collapsed flag; storage may be unavailable (private mode, blocked site data)
const readCollapsed = () => {
  try {
    return localStorage.getItem(SIDEBAR_COLLAPSED_KEY) === '1'
  } catch (err) {
    return false
  }
}

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const route = useRoute()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // --- Shell state -------------------------------------------------------
    const navItems = NAV_ITEMS
    const isCollapsed = ref(readCollapsed())
    const isDrawerOpen = ref(false)

    const toggleCollapsed = () => {
      isCollapsed.value = !isCollapsed.value
      try {
        localStorage.setItem(SIDEBAR_COLLAPSED_KEY, isCollapsed.value ? '1' : '0')
      } catch (err) {
        // Persistence is a convenience only; ignore storage failures
      }
    }

    const toggleDrawer = () => {
      isDrawerOpen.value = !isDrawerOpen.value
    }

    const closeDrawer = () => {
      isDrawerOpen.value = false
    }

    // Root path must match exactly, otherwise every route would mark Overview active
    const isActive = (path) => {
      return path === '/' ? route.path === '/' : route.path.startsWith(path)
    }

    // Breadcrumb label for the current route (falls back to Overview for unknown paths)
    const currentPageLabel = computed(() => {
      const match = NAV_ITEMS.find(item => isActive(item.path))
      return t(match ? match.labelKey : 'nav.overview')
    })

    // Mobile drawer closes whenever navigation happens
    watch(() => route.path, closeDrawer)

    // Escape closes the mobile drawer
    const handleKeydown = (event) => {
      if (event.key === 'Escape' && isDrawerOpen.value) {
        closeDrawer()
      }
    }

    // --- Tasks -------------------------------------------------------------
    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(() => {
      loadTasks()
      window.addEventListener('keydown', handleKeydown)
    })

    onBeforeUnmount(() => {
      window.removeEventListener('keydown', handleKeydown)
    })

    return {
      t,
      navItems,
      isCollapsed,
      isDrawerOpen,
      toggleCollapsed,
      toggleDrawer,
      closeDrawer,
      isActive,
      currentPageLabel,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
/* ==========================================================================
   Design tokens — the single source of truth. Everything else consumes var(--…).
   ========================================================================== */
:root {
  /* Typography */
  --font-sans: 'Manrope', 'Hiragino Sans', 'Noto Sans JP', system-ui, -apple-system, 'Segoe UI', sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, 'SF Mono', Menlo, monospace;

  /* Sidebar (dark) */
  --sidebar-bg: #0b1120;
  --sidebar-bg-hover: #141c30;
  --sidebar-bg-active: #1a2440;
  --sidebar-border: rgba(148, 163, 184, 0.12);
  --sidebar-text: #8b98ad;
  --sidebar-text-strong: #f1f5f9;
  --sidebar-label: #56627a;

  /* Canvas & surfaces */
  --bg-canvas: #f4f5f7;
  --surface: #ffffff;
  --surface-muted: #f8f9fb;
  --surface-hover: #f5f7fa;
  --border: #e5e7eb;
  --border-strong: #d1d5db;

  /* Text */
  --text: #0f172a;
  --text-2: #334155;
  --text-3: #64748b;
  --text-4: #94a3b8;

  /* Accent (cobalt) */
  --accent: #3461f5;
  --accent-hover: #2850d8;
  --accent-soft: #edf1ff;
  --accent-ring: rgba(52, 97, 245, 0.22);

  /* Status — fg / soft bg / border */
  --success: #059669; --success-soft: #ecfdf5; --success-border: #a7f3d0;
  --warning: #d97706; --warning-soft: #fffbeb; --warning-border: #fde68a;
  --danger:  #dc2626; --danger-soft:  #fef2f2; --danger-border:  #fecaca;
  --info:    #2563eb; --info-soft:    #eff6ff; --info-border:    #bfdbfe;
  --neutral: #475569; --neutral-soft: #f1f5f9; --neutral-border: #e2e8f0;

  /* Chart palette (use in this order for series) */
  --chart-1: #3461f5; /* cobalt */
  --chart-2: #14b8a6; /* teal */
  --chart-3: #f59e0b; /* amber */
  --chart-4: #8b5cf6; /* violet (sparingly) */
  --chart-5: #ef4444; /* red */
  --chart-grid: #eef0f3;
  --chart-axis: #94a3b8;

  /* Radius */
  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 14px;
  --radius-pill: 999px;

  /* Shadows */
  --shadow-xs: 0 1px 2px rgba(16, 24, 40, 0.04);
  --shadow-sm: 0 1px 3px rgba(16, 24, 40, 0.06), 0 1px 2px rgba(16, 24, 40, 0.04);
  --shadow-md: 0 8px 20px -6px rgba(16, 24, 40, 0.10), 0 2px 4px -2px rgba(16, 24, 40, 0.05);
  --shadow-lg: 0 24px 48px -12px rgba(16, 24, 40, 0.22);

  /* Spacing scale (4px grid) */
  --space-1: 4px;  --space-2: 8px;  --space-3: 12px; --space-4: 16px;
  --space-5: 20px; --space-6: 24px; --space-8: 32px; --space-10: 40px; --space-12: 48px;

  /* Layout */
  --sidebar-w: 248px;
  --sidebar-w-collapsed: 72px;
  --topbar-h: 60px;
  --content-max: 1440px;

  /* Motion */
  --ease: cubic-bezier(0.2, 0.7, 0.2, 1);
  --dur-fast: 120ms;
  --dur: 200ms;
}

/* ==========================================================================
   Base
   ========================================================================== */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html {
  -webkit-text-size-adjust: 100%;
}

body {
  font-family: var(--font-sans);
  font-size: 0.875rem;
  line-height: 1.5;
  background: var(--bg-canvas);
  color: var(--text-2);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

button,
input,
select,
textarea {
  font: inherit;
  color: inherit;
}

a {
  color: var(--accent);
}

::selection {
  background: var(--accent-soft);
  color: var(--text);
}

:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

/* Thin, subtle scrollbars */
* {
  scrollbar-width: thin;
  scrollbar-color: var(--border-strong) transparent;
}

*::-webkit-scrollbar {
  width: 10px;
  height: 10px;
}

*::-webkit-scrollbar-track {
  background: transparent;
}

*::-webkit-scrollbar-thumb {
  background: var(--border-strong);
  border: 3px solid transparent;
  border-radius: var(--radius-pill);
  background-clip: content-box;
}

*::-webkit-scrollbar-thumb:hover {
  background-color: var(--text-4);
}

/* ==========================================================================
   Shell layout
   ========================================================================== */
.app {
  display: flex;
  min-height: 100vh;
}

/* --- Sidebar --- */
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  width: var(--sidebar-w);
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  background: var(--sidebar-bg);
  border-right: 1px solid var(--sidebar-border);
  color: var(--sidebar-text);
  overflow: hidden;
  z-index: 50;
  transition: width var(--dur) var(--ease), transform var(--dur) var(--ease);
}

/* Dot-grid texture that fades out toward the bottom */
.sidebar::before {
  content: '';
  position: absolute;
  inset: 0;
  background-image: radial-gradient(rgba(255, 255, 255, 0.035) 1px, transparent 1px);
  background-size: 16px 16px;
  -webkit-mask-image: linear-gradient(to bottom, #000 0%, transparent 70%);
  mask-image: linear-gradient(to bottom, #000 0%, transparent 70%);
  pointer-events: none;
}

.sidebar > * {
  position: relative;
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-h);
  padding: 0 var(--space-5);
  border-bottom: 1px solid var(--sidebar-border);
  flex-shrink: 0;
}

.brand-mark {
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  background: var(--accent);
  color: #ffffff;
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.08) inset;
}

.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: 1.25;
}

.brand-name {
  font-size: 0.9375rem;
  font-weight: 700;
  letter-spacing: -0.01em;
  color: var(--sidebar-text-strong);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-subtitle {
  font-size: 0.75rem;
  font-weight: 500;
  color: var(--sidebar-text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-nav {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: var(--space-5) var(--space-3);
  overflow-y: auto;
  overflow-x: hidden;
  scrollbar-color: var(--sidebar-bg-active) transparent;
}

.nav-section-label {
  padding: 0 var(--space-3);
  margin-bottom: var(--space-2);
  font-size: 0.6875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--sidebar-label);
  white-space: nowrap;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  width: 100%;
  height: 40px;
  padding: 0 var(--space-3);
  border: none;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--sidebar-text);
  font-size: 0.875rem;
  font-weight: 600;
  text-decoration: none;
  text-align: left;
  white-space: nowrap;
  cursor: pointer;
  transition: background-color var(--dur-fast) var(--ease), color var(--dur-fast) var(--ease);
}

.nav-item:hover {
  background: var(--sidebar-bg-hover);
  color: var(--sidebar-text-strong);
}

.nav-item:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: -2px;
}

.nav-item.active {
  background: var(--sidebar-bg-active);
  color: #ffffff;
}

/* 3px accent bar on the left edge of the active item */
.nav-item.active::before {
  content: '';
  position: absolute;
  left: 0;
  top: var(--space-2);
  bottom: var(--space-2);
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--accent);
}

.nav-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

/* Lighter accent so the icon reads on the dark active background */
.nav-item.active .nav-icon {
  color: #7c9bff;
}

.nav-label {
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-footer {
  flex-shrink: 0;
  padding: var(--space-3);
  border-top: 1px solid var(--sidebar-border);
}

.collapse-icon {
  transition: transform var(--dur) var(--ease);
}

/* --- Collapsed sidebar (desktop only; mobile always shows the full drawer) --- */
@media (min-width: 901px) {
  .sidebar-collapsed .sidebar {
    width: var(--sidebar-w-collapsed);
  }

  .sidebar-collapsed .brand-text,
  .sidebar-collapsed .nav-label {
    display: none;
  }

  /* Keep the section break visible as a hairline instead of the eyebrow text */
  .sidebar-collapsed .nav-section-label {
    height: 1px;
    margin: 0 var(--space-2) var(--space-3);
    padding: 0;
    font-size: 0;
    background: var(--sidebar-border);
  }

  .sidebar-collapsed .nav-item {
    justify-content: center;
    padding: 0;
    gap: 0;
  }

  .sidebar-collapsed .collapse-icon {
    transform: rotate(180deg);
  }
}

/* --- Mobile overlay --- */
.sidebar-overlay {
  position: fixed;
  inset: 0;
  background: rgba(11, 17, 32, 0.45);
  z-index: 55;
}

.overlay-fade-enter-active,
.overlay-fade-leave-active {
  transition: opacity var(--dur) var(--ease);
}

.overlay-fade-enter-from,
.overlay-fade-leave-to {
  opacity: 0;
}

/* --- Body column --- */
.app-body {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

/* --- Topbar --- */
.topbar {
  position: sticky;
  top: 0;
  z-index: 40;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-h);
  padding: 0 var(--space-8);
  background: rgba(255, 255, 255, 0.92);
  -webkit-backdrop-filter: saturate(180%) blur(8px);
  backdrop-filter: saturate(180%) blur(8px);
  border-bottom: 1px solid var(--border);
}

.topbar-menu-btn {
  display: none;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  margin-left: calc(var(--space-2) * -1);
  border: none;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--text-2);
  cursor: pointer;
  transition: background-color var(--dur-fast) var(--ease);
}

.topbar-menu-btn:hover {
  background: var(--surface-hover);
  color: var(--text);
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  min-width: 0;
  font-size: 0.875rem;
  white-space: nowrap;
}

.breadcrumb-root {
  color: var(--text-3);
  font-weight: 500;
}

.breadcrumb-sep {
  color: var(--text-4);
}

.breadcrumb-current {
  color: var(--text);
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
}

.topbar-actions {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex-shrink: 0;
}

/* --- Main content --- */
.main-content {
  flex: 1;
  width: 100%;
  background: var(--bg-canvas);
  padding: var(--space-8);
}

.content-inner {
  max-width: var(--content-max);
  margin: 0 auto;
}

/* --- Route transition: fade + 6px rise --- */
.page-enter-active,
.page-leave-active {
  transition: opacity 180ms var(--ease), transform 180ms var(--ease);
}

.page-enter-from {
  opacity: 0;
  transform: translateY(6px);
}

.page-leave-to {
  opacity: 0;
}

/* Staggered entrance for KPI cards */
@keyframes stat-rise {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
  to {
    opacity: 1;
    transform: none;
  }
}

.stats-grid > * {
  animation: stat-rise 320ms var(--ease) both;
}

.stats-grid > *:nth-child(1) { animation-delay: 0ms; }
.stats-grid > *:nth-child(2) { animation-delay: 40ms; }
.stats-grid > *:nth-child(3) { animation-delay: 80ms; }
.stats-grid > *:nth-child(4) { animation-delay: 120ms; }
.stats-grid > *:nth-child(5) { animation-delay: 160ms; }
.stats-grid > *:nth-child(6) { animation-delay: 200ms; }

/* --- Responsive shell --- */
@media (max-width: 1200px) {
  .topbar {
    padding: 0 var(--space-6);
  }

  .main-content {
    padding: var(--space-6);
  }
}

/* Mobile: sidebar becomes an off-canvas drawer */
@media (max-width: 900px) {
  .sidebar {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    z-index: 60;
    transform: translateX(-100%);
  }

  .drawer-open .sidebar {
    transform: translateX(0);
    box-shadow: var(--shadow-lg);
  }

  .sidebar-footer {
    display: none;
  }

  .topbar-menu-btn {
    display: inline-flex;
  }
}

@media (max-width: 640px) {
  .topbar {
    padding: 0 var(--space-4);
  }

  .main-content {
    padding: var(--space-4);
  }

  /* Save room for the topbar controls: show only the current page */
  .breadcrumb-root,
  .breadcrumb-sep {
    display: none;
  }
}

/* ==========================================================================
   Global component classes (consumed by views)
   ========================================================================== */

/* --- Page header --- */
.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: 1.625rem;
  font-weight: 700;
  line-height: 1.25;
  letter-spacing: -0.02em;
  color: var(--text);
  margin-bottom: var(--space-1);
}

.page-header p {
  font-size: 0.9375rem;
  font-weight: 500;
  color: var(--text-3);
}

/* --- KPI stats --- */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: var(--space-5);
  margin-bottom: var(--space-6);
}

.stat-card {
  /* Size container so .stat-value can scale with the card width (long JPY values) */
  container-type: inline-size;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: var(--space-5) var(--space-6);
  box-shadow: var(--shadow-xs);
  transition: box-shadow var(--dur) var(--ease), border-color var(--dur) var(--ease), transform var(--dur) var(--ease);
}

.stat-card:hover {
  box-shadow: var(--shadow-md);
  border-color: var(--border-strong);
  transform: translateY(-1px);
}

.stat-label {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin-bottom: var(--space-2);
  font-size: 0.6875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-3);
}

/*
 * KPI values use the sans face with tabular figures: mono at display size is
 * too wide and makes long currency values (e.g. $31,166,853) wrap in narrow cards.
 * Mono stays for tables, IDs and SKUs.
 */
.stat-value {
  font-family: var(--font-sans);
  font-variant-numeric: tabular-nums;
  /* Shrinks in narrow cards (12.5% of card content width) so values like ¥2,892,225,000 never overflow */
  font-size: clamp(1.125rem, 12.5cqi, 1.75rem);
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.025em;
  white-space: nowrap;
  color: var(--text);
}

/* Status variants: color the value and prefix the label with an 8px dot */
.stat-card.success .stat-label::before,
.stat-card.warning .stat-label::before,
.stat-card.danger .stat-label::before,
.stat-card.info .stat-label::before {
  content: '';
  width: 8px;
  height: 8px;
  flex-shrink: 0;
  border-radius: 50%;
  background: currentColor;
}

.stat-card.success .stat-value,
.stat-card.success .stat-label::before { color: var(--success); }

.stat-card.warning .stat-value,
.stat-card.warning .stat-label::before { color: var(--warning); }

.stat-card.danger .stat-value,
.stat-card.danger .stat-label::before { color: var(--danger); }

.stat-card.info .stat-value,
.stat-card.info .stat-label::before { color: var(--info); }

/* --- Cards --- */
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  box-shadow: var(--shadow-xs);
  margin-bottom: var(--space-6);
}

/* No divider line: whitespace separates header from body */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  flex-wrap: wrap;
  margin-bottom: var(--space-4);
}

.card-title {
  font-size: 1rem;
  font-weight: 700;
  line-height: 1.4;
  letter-spacing: -0.01em;
  color: var(--text);
}

.card-subtitle {
  margin-top: 2px;
  font-size: 0.8125rem;
  color: var(--text-3);
}

/* --- Tables --- */
/* Negative margin lets rows run edge to edge inside a .card (matches card padding) */
.table-container {
  overflow-x: auto;
  margin: 0 calc(var(--space-6) * -1);
}

table {
  width: 100%;
  border-collapse: collapse;
}

th {
  text-align: left;
  padding: 10px var(--space-4);
  background: var(--surface-muted);
  border-bottom: 1px solid var(--border);
  font-size: 0.6875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-3);
  white-space: nowrap;
}

td {
  padding: var(--space-3) var(--space-4);
  border-top: 1px solid #f0f1f4;
  font-size: 0.875rem;
  color: var(--text-2);
}

tbody tr:first-child td {
  border-top: none;
}

.table-container th:first-child,
.table-container td:first-child {
  padding-left: var(--space-6);
}

.table-container th:last-child,
.table-container td:last-child {
  padding-right: var(--space-6);
}

tbody tr {
  transition: background-color var(--dur-fast) var(--ease);
}

tbody tr:hover {
  background: var(--surface-hover);
}

/* Numeric columns: right-aligned tabular mono */
th.num,
td.num,
.num {
  text-align: right;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

th.num {
  font-family: var(--font-sans);
}

/* --- Badges --- */
.badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 2px 10px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--neutral-border);
  background: var(--neutral-soft);
  color: var(--neutral);
  font-size: 0.75rem;
  font-weight: 600;
  line-height: 1.5;
  text-transform: capitalize;
  white-space: nowrap;
}

.badge::before {
  content: '';
  width: 6px;
  height: 6px;
  flex-shrink: 0;
  border-radius: 50%;
  background: currentColor;
}

.badge.success,
.badge.increasing {
  background: var(--success-soft);
  border-color: var(--success-border);
  color: var(--success);
}

.badge.warning,
.badge.medium {
  background: var(--warning-soft);
  border-color: var(--warning-border);
  color: var(--warning);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--danger-soft);
  border-color: var(--danger-border);
  color: var(--danger);
}

.badge.info,
.badge.stable,
.badge.low {
  background: var(--info-soft);
  border-color: var(--info-border);
  color: var(--info);
}

.badge.neutral {
  background: var(--neutral-soft);
  border-color: var(--neutral-border);
  color: var(--neutral);
}

/* --- Buttons --- */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  height: 36px;
  padding: 0 14px;
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  font-size: 0.875rem;
  font-weight: 600;
  line-height: 1;
  white-space: nowrap;
  text-decoration: none;
  cursor: pointer;
  transition: background-color var(--dur-fast) var(--ease), border-color var(--dur-fast) var(--ease), color var(--dur-fast) var(--ease), box-shadow var(--dur-fast) var(--ease);
}

.btn:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px var(--accent-ring);
}

.btn:disabled,
.btn[aria-disabled='true'] {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn svg {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}

.btn-primary {
  background: var(--accent);
  border-color: var(--accent);
  color: #ffffff;
  box-shadow: var(--shadow-xs);
}

.btn-primary:hover:not(:disabled) {
  background: var(--accent-hover);
  border-color: var(--accent-hover);
}

.btn-secondary {
  background: var(--surface);
  border-color: var(--border);
  color: var(--text);
  box-shadow: var(--shadow-xs);
}

.btn-secondary:hover:not(:disabled) {
  background: var(--surface-hover);
  border-color: var(--border-strong);
}

.btn-ghost {
  background: transparent;
  color: var(--text-2);
}

.btn-ghost:hover:not(:disabled) {
  background: var(--surface-hover);
  color: var(--text);
}

/* Extra: destructive action */
.btn-danger {
  background: var(--danger);
  border-color: var(--danger);
  color: #ffffff;
}

.btn-danger:hover:not(:disabled) {
  filter: brightness(0.92);
}

.btn-sm {
  height: 30px;
  padding: 0 10px;
  font-size: 0.8125rem;
}

/* Extra: square icon-only button (combine with .btn-ghost / .btn-secondary) */
.btn-icon {
  width: 36px;
  padding: 0;
}

.btn-icon.btn-sm {
  width: 30px;
}

/* --- Form controls --- */
.input,
.select {
  height: 36px;
  padding: 0 var(--space-3);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-md);
  background-color: var(--surface);
  color: var(--text);
  font-size: 0.875rem;
  transition: border-color var(--dur-fast) var(--ease), box-shadow var(--dur-fast) var(--ease);
}

.input::placeholder {
  color: var(--text-4);
}

.input:hover,
.select:hover {
  border-color: var(--text-4);
}

.input:focus,
.select:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-ring);
}

textarea.input {
  height: auto;
  min-height: 80px;
  padding: var(--space-2) var(--space-3);
  line-height: 1.5;
  resize: vertical;
}

/* Custom chevron (data URI cannot read CSS vars; stroke = --text-3) */
.select {
  appearance: none;
  -webkit-appearance: none;
  padding-right: var(--space-8);
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%2364748b' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 10px center;
  background-size: 16px 16px;
  cursor: pointer;
}

/* --- Feedback states --- */
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  padding: var(--space-12);
  color: var(--text-3);
  font-size: 0.875rem;
  font-weight: 500;
}

.loading::before {
  content: '';
  width: 16px;
  height: 16px;
  flex-shrink: 0;
  border: 2px solid var(--accent-ring);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

.error {
  background: var(--danger-soft);
  border: 1px solid var(--danger-border);
  color: var(--danger);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  margin-bottom: var(--space-6);
  font-size: 0.875rem;
  font-weight: 500;
}

.empty-state {
  padding: var(--space-12);
  text-align: center;
  color: var(--text-3);
  font-size: 0.875rem;
}

/* --- Small screens --- */
@media (max-width: 640px) {
  .card {
    padding: var(--space-5);
  }

  .table-container {
    margin: 0 calc(var(--space-5) * -1);
  }

  .table-container th:first-child,
  .table-container td:first-child {
    padding-left: var(--space-5);
  }

  .table-container th:last-child,
  .table-container td:last-child {
    padding-right: var(--space-5);
  }

  .stat-card {
    padding: var(--space-4) var(--space-5);
  }
}

/* --- Reduced motion: disable transitions, transforms and staggered entrances --- */
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-delay: 0ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }

  .stat-card:hover {
    transform: none;
  }

  /* Keep the loading indicator meaningful without motion */
  .loading::before {
    border-color: var(--accent);
  }
}
</style>
