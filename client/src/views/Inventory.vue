<template>
  <div class="inventory">
    <div class="page-header">
      <h2>{{ t('inventory.title') }}</h2>
      <p>{{ t('inventory.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card">
        <div class="card-header">
          <div class="card-heading">
            <h3 class="card-title">{{ t('inventory.stockLevels') }}</h3>
            <p class="card-subtitle">
              <span class="count">{{ filteredItems.length }}</span> {{ t('inventory.skus') }}
            </p>
          </div>
          <div class="search-box">
            <svg class="search-icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
              <path fill-rule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clip-rule="evenodd" />
            </svg>
            <input
              v-model="searchQuery"
              type="text"
              :placeholder="t('inventory.searchPlaceholder')"
              :aria-label="t('inventory.searchPlaceholder')"
              class="input search-input"
            />
            <button
              v-if="searchQuery"
              type="button"
              @click="searchQuery = ''"
              class="clear-search"
              :title="t('inventory.clearSearch')"
              :aria-label="t('inventory.clearSearch')"
            >
              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
              </svg>
            </button>
          </div>
        </div>
        <div class="table-container">
          <table class="inventory-table">
            <thead>
              <tr>
                <th>{{ t('inventory.table.sku') }}</th>
                <th>{{ t('inventory.table.itemName') }}</th>
                <th>{{ t('inventory.table.category') }}</th>
                <th class="num">{{ t('inventory.table.quantityOnHand') }}</th>
                <th class="num">{{ t('inventory.table.reorderPoint') }}</th>
                <th class="num">{{ t('inventory.table.unitCost') }}</th>
                <th class="num">{{ t('inventory.table.totalValue') }}</th>
                <th>{{ t('inventory.table.location') }}</th>
                <th>{{ t('inventory.table.status') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="item in filteredItems"
                :key="item.id"
                class="clickable-row"
                @click="showItemDetail(item)"
              >
                <td class="cell-code">{{ item.sku }}</td>
                <td class="cell-name">{{ translateProductName(item.name) }}</td>
                <td class="nowrap">{{ translateCategory(item.category) }}</td>
                <td class="num">
                  <div class="qty-cell">
                    <span class="qty-value">{{ item.quantity_on_hand }}</span>
                    <!--
                      Purely visual stock meter: on-hand quantity relative to twice the
                      reorder point (so the reorder point sits at 50%), clamped to 0-100%.
                      Color reuses the existing status class so it always matches the badge.
                    -->
                    <div class="stock-meter" aria-hidden="true">
                      <div
                        :class="['stock-meter-fill', getStockStatusClass(item)]"
                        :style="{ width: (item.reorder_point > 0 ? Math.min(100, Math.max(0, item.quantity_on_hand / (item.reorder_point * 2) * 100)) : 100) + '%' }"
                      ></div>
                    </div>
                  </div>
                </td>
                <td class="num muted">{{ item.reorder_point }}</td>
                <td class="num muted">{{ currencySymbol }}{{ item.unit_cost.toFixed(2) }}</td>
                <td class="num strong">{{ currencySymbol }}{{ (item.quantity_on_hand * item.unit_cost).toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) }}</td>
                <td class="nowrap">{{ translateWarehouse(item.location) }}</td>
                <td>
                  <span :class="['badge', getStockStatusClass(item)]">
                    {{ getStockStatus(item) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-if="filteredItems.length === 0" class="empty-state">
            {{ t('common.noData') }}
          </div>
        </div>
      </div>
    </div>

    <InventoryDetailModal
      :is-open="showItemModal"
      :inventory-item="selectedItem"
      @close="showItemModal = false"
    />
  </div>
</template>

<script>
import { ref, onMounted, watch, computed } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'
import InventoryDetailModal from '../components/InventoryDetailModal.vue'

export default {
  name: 'Inventory',
  components: {
    InventoryDetailModal
  },
  setup() {
    const { t, currentCurrency, translateProductName, translateWarehouse } = useI18n()

    const currencySymbol = computed(() => {
      return currentCurrency.value === 'JPY' ? '¥' : '$'
    })

    const loading = ref(true)
    const error = ref(null)
    const items = ref([])
    const searchQuery = ref('')

    // Modal state
    const showItemModal = ref(false)
    const selectedItem = ref(null)

    // Use shared filters
    const { selectedLocation, selectedCategory, getCurrentFilters } = useFilters()

    // Stock status order for sorting (using status keys)
    const STATUS_ORDER = { 'lowStock': 0, 'adequate': 1, 'inStock': 2 }

    // Get stock status key (for sorting and translation)
    const getStockStatusKey = (item) => {
      if (item.quantity_on_hand <= item.reorder_point) {
        return 'lowStock'
      } else if (item.quantity_on_hand <= item.reorder_point * 1.5) {
        return 'adequate'
      } else {
        return 'inStock'
      }
    }

    // Computed property to filter items by search query and sort by stock status
    const filteredItems = computed(() => {
      let filtered = items.value

      // Apply search filter if query exists
      if (searchQuery.value.trim()) {
        const query = searchQuery.value.toLowerCase().trim()
        filtered = filtered.filter(item =>
          item.name.toLowerCase().includes(query)
        )
      }

      // Sort by stock status: Low Stock first, then Adequate, then In Stock
      // Always create a copy to avoid mutating the original array
      return filtered.slice().sort((a, b) => {
        const statusA = getStockStatusKey(a)
        const statusB = getStockStatusKey(b)
        return STATUS_ORDER[statusA] - STATUS_ORDER[statusB]
      })
    })

    const loadInventory = async () => {
      try {
        loading.value = true
        const filters = getCurrentFilters()
        // Inventory doesn't support month/status filters, only warehouse and category
        items.value = await api.getInventory({
          warehouse: filters.warehouse,
          category: filters.category
        })
      } catch (err) {
        error.value = 'Failed to load inventory: ' + err.message
      } finally {
        loading.value = false
      }
    }

    // Watch for filter changes and reload data
    watch([selectedLocation, selectedCategory], () => {
      loadInventory()
    })

    const getStockStatus = (item) => {
      const key = getStockStatusKey(item)
      return t(`status.${key}`)
    }

    const getStockStatusClass = (item) => {
      if (item.quantity_on_hand <= item.reorder_point) {
        return 'danger'
      } else if (item.quantity_on_hand <= item.reorder_point * 1.5) {
        return 'warning'
      } else {
        return 'success'
      }
    }

    const translateCategory = (category) => {
      const categoryMap = {
        'Circuit Boards': t('categories.circuitBoards'),
        'Sensors': t('categories.sensors'),
        'Actuators': t('categories.actuators'),
        'Controllers': t('categories.controllers'),
        'Power Supplies': t('categories.powerSupplies')
      }
      return categoryMap[category] || category
    }

    const showItemDetail = (item) => {
      selectedItem.value = item
      showItemModal.value = true
    }

    onMounted(loadInventory)

    return {
      t,
      loading,
      error,
      items,
      searchQuery,
      filteredItems,
      getStockStatus,
      getStockStatusClass,
      translateCategory,
      showItemModal,
      selectedItem,
      showItemDetail,
      currencySymbol,
      translateProductName,
      translateWarehouse
    }
  }
}
</script>

<style scoped>
/* Short categorical values (category, warehouse) stay on one line; the table scrolls if needed */
.nowrap {
  white-space: nowrap;
}

/* Layout, card, table, badge, input and state styles come from the global
   classes in App.vue; only view-specific pieces live here. */

/* Card header: title + count on the left, search on the right */
.card-header {
  gap: var(--space-4);
  flex-wrap: wrap;
}

.card-heading {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  min-width: 0;
}

.card-heading .card-title,
.card-heading .card-subtitle {
  margin: 0;
}

.count {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-weight: 600;
  color: var(--text-2);
}

/* Search field with leading icon and trailing clear button */
.search-box {
  position: relative;
  display: flex;
  align-items: center;
  width: 320px;
  max-width: 100%;
}

.search-icon {
  position: absolute;
  left: var(--space-3);
  width: 16px;
  height: 16px;
  color: var(--text-4);
  pointer-events: none;
}

.search-input {
  width: 100%;
  padding-left: var(--space-8);
  padding-right: var(--space-8);
}

.clear-search {
  position: absolute;
  right: var(--space-1);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  padding: 0;
  background: transparent;
  border: none;
  border-radius: var(--radius-sm);
  color: var(--text-4);
  cursor: pointer;
  transition: background-color var(--dur-fast) var(--ease), color var(--dur-fast) var(--ease);
}

.clear-search:hover {
  background: var(--surface-hover);
  color: var(--text-2);
}

.clear-search:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px var(--accent-ring);
}

.clear-search svg {
  width: 16px;
  height: 16px;
}

/* Table cells */
.inventory-table {
  min-width: 960px;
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

/* Quantity + slim stock meter stacked, right-aligned */
.qty-cell {
  display: inline-flex;
  flex-direction: column;
  align-items: flex-end;
  gap: var(--space-1);
  min-width: 72px;
}

.qty-value {
  color: var(--text);
  font-weight: 600;
}

.stock-meter {
  width: 72px;
  height: 6px;
  border-radius: var(--radius-pill);
  background: var(--neutral-soft);
  overflow: hidden;
}

.stock-meter-fill {
  height: 100%;
  border-radius: var(--radius-pill);
  background: var(--neutral);
  transition: width var(--dur) var(--ease);
}

.stock-meter-fill.success { background: var(--success); }
.stock-meter-fill.warning { background: var(--warning); }
.stock-meter-fill.danger { background: var(--danger); }

/* Clickable rows open the detail modal */
.clickable-row {
  cursor: pointer;
  transition: background-color var(--dur-fast) var(--ease);
}

.clickable-row:hover {
  background: var(--surface-hover);
}

@media (max-width: 900px) {
  .search-box {
    width: 260px;
  }
}

@media (max-width: 640px) {
  .card-header {
    flex-direction: column;
    align-items: stretch;
  }

  .search-box {
    width: 100%;
  }
}

@media (prefers-reduced-motion: reduce) {
  .stock-meter-fill,
  .clickable-row,
  .clear-search {
    transition: none;
  }
}
</style>
