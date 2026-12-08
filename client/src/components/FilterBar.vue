<template>
  <div class="filters-bar">
    <div class="filters-container">
      <div class="filters-grid">
        <!--
          Each filter is a pill: the <label> wraps a muted prefix and a native <select>,
          so clicking the prefix focuses the control. `.active` highlights non-"all" values.
        -->
        <label class="filter-pill" :class="{ active: selectedPeriod !== 'all' }">
          <span class="filter-pill-label">{{ t('filters.timePeriod') }}</span>
          <select v-model="selectedPeriod" class="filter-select">
            <option value="all">{{ t('filters.allMonths') }}</option>
            <option value="2025-01">{{ t('months.january') }}</option>
            <option value="2025-02">{{ t('months.february') }}</option>
            <option value="2025-03">{{ t('months.march') }}</option>
            <option value="2025-04">{{ t('months.april') }}</option>
            <option value="2025-05">{{ t('months.may') }}</option>
            <option value="2025-06">{{ t('months.june') }}</option>
            <option value="2025-07">{{ t('months.july') }}</option>
            <option value="2025-08">{{ t('months.august') }}</option>
            <option value="2025-09">{{ t('months.september') }}</option>
            <option value="2025-10">{{ t('months.october') }}</option>
            <option value="2025-11">{{ t('months.november') }}</option>
            <option value="2025-12">{{ t('months.december') }}</option>
          </select>
          <svg class="filter-chevron" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M6 9l6 6 6-6" />
          </svg>
        </label>

        <label class="filter-pill" :class="{ active: selectedLocation !== 'all' }">
          <span class="filter-pill-label">{{ t('filters.location') }}</span>
          <select v-model="selectedLocation" class="filter-select">
            <option value="all">{{ t('filters.all') }}</option>
            <option value="San Francisco">{{ t('warehouses.sanFrancisco') }}</option>
            <option value="London">{{ t('warehouses.london') }}</option>
            <option value="Tokyo">{{ t('warehouses.tokyo') }}</option>
          </select>
          <svg class="filter-chevron" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M6 9l6 6 6-6" />
          </svg>
        </label>

        <label class="filter-pill" :class="{ active: selectedCategory !== 'all' }">
          <span class="filter-pill-label">{{ t('filters.category') }}</span>
          <select v-model="selectedCategory" class="filter-select">
            <option value="all">{{ t('filters.all') }}</option>
            <option value="circuit boards">{{ t('categories.circuitBoards') }}</option>
            <option value="sensors">{{ t('categories.sensors') }}</option>
            <option value="actuators">{{ t('categories.actuators') }}</option>
            <option value="controllers">{{ t('categories.controllers') }}</option>
            <option value="power supplies">{{ t('categories.powerSupplies') }}</option>
          </select>
          <svg class="filter-chevron" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M6 9l6 6 6-6" />
          </svg>
        </label>

        <label class="filter-pill" :class="{ active: selectedStatus !== 'all' }">
          <span class="filter-pill-label">{{ t('filters.orderStatus') }}</span>
          <select v-model="selectedStatus" class="filter-select">
            <option value="all">{{ t('filters.all') }}</option>
            <option value="delivered">{{ t('status.delivered') }}</option>
            <option value="shipped">{{ t('status.shipped') }}</option>
            <option value="processing">{{ t('status.processing') }}</option>
            <option value="backordered">{{ t('status.backordered') }}</option>
          </select>
          <svg class="filter-chevron" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M6 9l6 6 6-6" />
          </svg>
        </label>
      </div>

      <button
        type="button"
        class="reset-filters-btn"
        @click="resetFilters"
        :disabled="!hasActiveFilters"
        :title="t('filters.resetAll')"
        :aria-label="t('filters.resetAll')"
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M3.5 12a8.5 8.5 0 1 0 2.5-6" />
          <path d="M3.5 4v4.5H8" />
        </svg>
        <span class="reset-label">{{ t('filters.reset') }}</span>
      </button>
    </div>
  </div>
</template>

<script>
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'

export default {
  name: 'FilterBar',
  setup() {
    const {
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      hasActiveFilters,
      resetFilters
    } = useFilters()

    const { t } = useI18n()

    return {
      t,
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      hasActiveFilters,
      resetFilters
    }
  }
}
</script>

<style scoped>
/* Sticky toolbar directly under the 60px topbar */
.filters-bar {
  position: sticky;
  top: var(--topbar-h);
  z-index: 30;
  background: var(--surface-muted);
  border-bottom: 1px solid var(--border);
  padding: 10px var(--space-8);
}

.filters-container {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.filters-grid {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
}

/* --- Pill select --- */
.filter-pill {
  position: relative;
  display: inline-flex;
  align-items: center;
  height: 32px;
  flex-shrink: 0;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-pill);
  color: var(--text);
  cursor: pointer;
  transition: border-color var(--dur-fast) var(--ease), background-color var(--dur-fast) var(--ease), box-shadow var(--dur-fast) var(--ease);
}

.filter-pill:hover {
  border-color: var(--border-strong);
}

.filter-pill:focus-within {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-ring);
}

.filter-pill-label {
  padding-left: var(--space-3);
  font-size: 0.75rem;
  font-weight: 500;
  color: var(--text-3);
  white-space: nowrap;
  pointer-events: none;
}

/* Native select stripped of chrome; padding-right leaves room for the chevron */
.filter-select {
  appearance: none;
  -webkit-appearance: none;
  height: 100%;
  padding: 0 28px 0 6px;
  border: none;
  background: transparent;
  color: inherit;
  font-size: 0.8125rem;
  font-weight: 600;
  cursor: pointer;
}

.filter-select:focus {
  outline: none;
}

/* Some platforms render options with the select's (accent) color; keep the list neutral */
.filter-select option {
  color: var(--text);
  font-weight: 500;
}

.filter-chevron {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-3);
  pointer-events: none;
}

/* Active (non-"all") filter */
.filter-pill.active {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent);
}

.filter-pill.active .filter-pill-label,
.filter-pill.active .filter-chevron {
  color: var(--accent);
}

/* --- Reset (ghost) --- */
.reset-filters-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 32px;
  padding: 0 10px;
  flex-shrink: 0;
  background: transparent;
  border: none;
  border-radius: var(--radius-pill);
  color: var(--text-3);
  font-size: 0.8125rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color var(--dur-fast) var(--ease), color var(--dur-fast) var(--ease);
}

.reset-filters-btn:hover:not(:disabled) {
  background: var(--surface-hover);
  color: var(--text);
}

.reset-filters-btn:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px var(--accent-ring);
}

.reset-filters-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.reset-filters-btn svg {
  flex-shrink: 0;
}

/* --- Responsive --- */
@media (max-width: 1200px) {
  .filters-bar {
    padding: 10px var(--space-6);
  }

  /* Icon-only reset on narrower screens */
  .reset-label {
    display: none;
  }

  .reset-filters-btn {
    width: 32px;
    padding: 0;
    justify-content: center;
  }
}

/* Small screens: single scrollable row instead of wrapping */
@media (max-width: 640px) {
  .filters-bar {
    padding: 10px var(--space-4);
  }

  .filters-grid {
    flex-wrap: nowrap;
    overflow-x: auto;
    scrollbar-width: none;
    /* Room for the focus ring inside the scroll container */
    padding: var(--space-1);
    margin: calc(var(--space-1) * -1);
  }

  .filters-grid::-webkit-scrollbar {
    display: none;
  }
}
</style>
