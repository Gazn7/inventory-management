<template>
  <div class="backlog">
    <div class="page-header">
      <h2>Backlog Management</h2>
      <p>Track and resolve inventory shortages</p>
    </div>

    <div v-if="loading" class="loading">Loading backlog...</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else class="page-sections">
      <div class="stats-grid">
        <div class="stat-card danger">
          <div class="stat-label">High Priority</div>
          <div class="stat-value">{{ getBacklogByPriority('high').length }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">Medium Priority</div>
          <div class="stat-value">{{ getBacklogByPriority('medium').length }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">Low Priority</div>
          <div class="stat-value">{{ getBacklogByPriority('low').length }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Total Backlog Items</div>
          <div class="stat-value">{{ backlogItems.length }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div class="card-heading">
            <h3 class="card-title">
              Backlog Items
              <span class="count-pill">{{ backlogItems.length }}</span>
            </h3>
          </div>
        </div>
        <div v-if="backlogItems.length === 0" class="empty-state all-clear">
          <svg class="all-clear-icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="9" />
            <path d="M8 12.5l2.5 2.5L16 9.5" />
          </svg>
          <p>No backlog items - all orders can be fulfilled!</p>
        </div>
        <div v-else class="table-container">
          <table class="backlog-table">
            <thead>
              <tr>
                <th>Order ID</th>
                <th>SKU</th>
                <th>Item Name</th>
                <th class="num">Quantity Needed</th>
                <th class="num">Quantity Available</th>
                <th>Shortage</th>
                <th class="num">Days Delayed</th>
                <th>Priority</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in backlogItems" :key="item.id">
                <td class="cell-code">{{ item.order_id }}</td>
                <td class="cell-code">{{ item.item_sku }}</td>
                <td class="cell-name">{{ item.item_name }}</td>
                <td class="num strong">{{ item.quantity_needed }}</td>
                <td class="num muted">{{ item.quantity_available }}</td>
                <td>
                  <span class="badge danger">
                    <span class="mono">{{ item.quantity_needed - item.quantity_available }}</span> units short
                  </span>
                </td>
                <td class="num">
                  <!-- More than a week late is critical (danger); otherwise a warning -->
                  <span :class="['delay', item.days_delayed > 7 ? 'danger' : 'warning']">
                    {{ item.days_delayed }} days
                  </span>
                </td>
                <td>
                  <span :class="['badge', item.priority]">
                    {{ item.priority }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, watch, computed } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'

export default {
  name: 'Backlog',
  setup() {
    const loading = ref(true)
    const error = ref(null)
    const allBacklogItems = ref([])
    const inventoryItems = ref([])

    // Use shared filters
    const { selectedLocation, selectedCategory, getCurrentFilters } = useFilters()

    // Filter backlog based on inventory filters
    const backlogItems = computed(() => {
      if (selectedLocation.value === 'all' && selectedCategory.value === 'all') {
        return allBacklogItems.value
      }

      // Get SKUs of items that match the filters
      const validSkus = new Set(inventoryItems.value.map(item => item.sku))
      return allBacklogItems.value.filter(b => validSkus.has(b.item_sku))
    })

    const loadBacklog = async () => {
      try {
        loading.value = true
        const filters = getCurrentFilters()

        const [backlogData, inventoryData] = await Promise.all([
          api.getBacklog(),
          api.getInventory({
            warehouse: filters.warehouse,
            category: filters.category
          })
        ])

        allBacklogItems.value = backlogData
        inventoryItems.value = inventoryData
      } catch (err) {
        error.value = 'Failed to load backlog: ' + err.message
      } finally {
        loading.value = false
      }
    }

    const getBacklogByPriority = (priority) => {
      return backlogItems.value.filter(item => item.priority === priority)
    }

    // Watch for filter changes and reload data
    watch([selectedLocation, selectedCategory], () => {
      loadBacklog()
    })

    onMounted(loadBacklog)

    return {
      loading,
      error,
      backlogItems,
      getBacklogByPriority
    }
  }
}
</script>

<style scoped>
/* Card, table, badge, stat-card and state styles come from the global
   classes in App.vue; only view-specific pieces live here. */

/* Consistent 24px vertical rhythm between KPI row and cards */
.page-sections {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

.page-sections > * {
  margin-top: 0;
  margin-bottom: 0;
}

.card-heading .card-title {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  margin: 0;
}

.count-pill {
  display: inline-flex;
  align-items: center;
  height: 22px;
  padding: 0 var(--space-2);
  border-radius: var(--radius-pill);
  background: var(--neutral-soft);
  border: 1px solid var(--neutral-border);
  color: var(--text-2);
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0;
}

/* Empty state: positive "all clear" message */
.all-clear {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-3);
}

.all-clear-icon {
  width: 32px;
  height: 32px;
  color: var(--success);
}

.all-clear p {
  margin: 0;
  font-size: 0.9375rem;
  font-weight: 600;
  color: var(--success);
}

/* Table cells */
.backlog-table {
  min-width: 900px;
}

.cell-code {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.8125rem;
  font-weight: 500;
  color: var(--text);
  white-space: nowrap;
}

.cell-name {
  color: var(--text);
  font-weight: 500;
}

.num.strong {
  color: var(--text);
  font-weight: 600;
}

.num.muted {
  color: var(--text-3);
}

.mono {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

.delay {
  font-weight: 600;
  white-space: nowrap;
}

.delay.danger { color: var(--danger); }
.delay.warning { color: var(--warning); }
</style>
