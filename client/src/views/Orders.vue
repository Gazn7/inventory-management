<template>
  <div class="orders">
    <div class="page-header">
      <h2>{{ t('orders.title') }}</h2>
      <p>{{ t('orders.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else class="page-sections">
      <div class="stats-grid">
        <div class="stat-card success">
          <div class="stat-label">{{ t('status.delivered') }}</div>
          <div class="stat-value">{{ getOrdersByStatus('Delivered').length }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t('status.shipped') }}</div>
          <div class="stat-value">{{ getOrdersByStatus('Shipped').length }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('status.processing') }}</div>
          <div class="stat-value">{{ getOrdersByStatus('Processing').length }}</div>
        </div>
        <div class="stat-card danger">
          <div class="stat-label">{{ t('status.backordered') }}</div>
          <div class="stat-value">{{ getOrdersByStatus('Backordered').length }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div class="card-heading">
            <h3 class="card-title">
              {{ t('orders.submittedOrders') }}
              <span class="count-pill">{{ restockingOrders.length }}</span>
            </h3>
            <p class="card-subtitle">{{ t('orders.submittedOrdersDescription') }}</p>
          </div>
        </div>
        <div v-if="restockingLoading" class="loading">{{ t('common.loading') }}</div>
        <div v-else-if="restockingError" class="error">{{ restockingError }}</div>
        <div v-else-if="restockingOrders.length === 0" class="empty-state">{{ t('orders.noSubmittedOrders') }}</div>
        <div v-else class="table-container">
          <table class="orders-table submitted-table">
            <thead>
              <tr>
                <th class="col-order-number">{{ t('orders.table.orderNumber') }}</th>
                <th class="col-date">{{ t('orders.submittedDate') }}</th>
                <th class="col-items">{{ t('orders.table.items') }}</th>
                <th class="col-value num">{{ t('orders.totalCost') }}</th>
                <th class="col-lead num">{{ t('orders.leadTime') }}</th>
                <th class="col-date">{{ t('orders.table.expectedDelivery') }}</th>
                <th class="col-status">{{ t('orders.table.status') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in restockingOrders" :key="order.id">
                <td class="col-order-number cell-code">{{ order.order_number }}</td>
                <td class="col-date">{{ formatDate(order.submitted_date) }}</td>
                <td class="col-items">
                  <details class="items-details">
                    <summary class="items-summary">
                      {{ t('orders.itemsCount', { count: order.items.length }) }}
                    </summary>
                    <div class="items-dropdown">
                      <div v-for="item in order.items" :key="item.sku" class="item-entry">
                        <span class="item-name">{{ translateProductName(item.name) }}</span>
                        <span class="item-meta">{{ t('orders.quantity') }}: <span class="mono">{{ item.quantity }}</span></span>
                      </div>
                    </div>
                  </details>
                </td>
                <td class="col-value num strong">{{ formatUsd(order.total_cost) }}</td>
                <td class="col-lead num">{{ t('orders.leadTimeDays', { days: order.lead_time_days }) }}</td>
                <td class="col-date">{{ formatDate(order.expected_delivery) }}</td>
                <td class="col-status">
                  <span :class="['badge', 'info']">{{ t('status.submitted') }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div class="card-heading">
            <h3 class="card-title">
              {{ t('orders.allOrders') }}
              <span class="count-pill">{{ orders.length }}</span>
            </h3>
          </div>
        </div>
        <div class="table-container">
          <table class="orders-table all-orders-table">
            <thead>
              <tr>
                <th class="col-order-number">{{ t('orders.table.orderNumber') }}</th>
                <th class="col-customer">{{ t('orders.table.customer') }}</th>
                <th class="col-items">{{ t('orders.table.items') }}</th>
                <th class="col-status">{{ t('orders.table.status') }}</th>
                <th class="col-date">{{ t('orders.table.orderDate') }}</th>
                <th class="col-date">{{ t('orders.table.expectedDelivery') }}</th>
                <th class="col-value num">{{ t('orders.table.totalValue') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in orders" :key="order.id">
                <td class="col-order-number cell-code">{{ order.order_number }}</td>
                <td class="col-customer">{{ translateCustomerName(order.customer) }}</td>
                <td class="col-items">
                  <details class="items-details">
                    <summary class="items-summary">
                      {{ t('orders.itemsCount', { count: order.items.length }) }}
                    </summary>
                    <div class="items-dropdown">
                      <div v-for="(item, idx) in order.items" :key="idx" class="item-entry">
                        <span class="item-name">{{ translateProductName(item.name) }}</span>
                        <span class="item-meta">{{ t('orders.quantity') }}: <span class="mono">{{ item.quantity }} @ {{ currencySymbol }}{{ item.unit_price }}</span></span>
                      </div>
                    </div>
                  </details>
                </td>
                <td class="col-status">
                  <span :class="['badge', getOrderStatusClass(order.status)]">
                    {{ t(`status.${order.status.toLowerCase()}`) }}
                  </span>
                </td>
                <td class="col-date">{{ formatDate(order.order_date) }}</td>
                <td class="col-date">{{ formatDate(order.expected_delivery) }}</td>
                <td class="col-value num strong">{{ currencySymbol }}{{ order.total_value.toLocaleString() }}</td>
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
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

export default {
  name: 'Orders',
  setup() {
    const { t, currentCurrency, translateProductName, translateCustomerName } = useI18n()

    const currencySymbol = computed(() => {
      return currentCurrency.value === 'JPY' ? '¥' : '$'
    })
    const loading = ref(true)
    const error = ref(null)
    const orders = ref([])

    // Submitted (restocking) orders have their own state so a failure here
    // never blanks the main orders page, and they are intentionally not tied
    // to the global filters (they have no warehouse/category).
    const restockingOrders = ref([])
    const restockingLoading = ref(true)
    const restockingError = ref(null)

    // Use shared filters
    const {
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      getCurrentFilters
    } = useFilters()

    const loadOrders = async () => {
      try {
        loading.value = true
        const filters = getCurrentFilters()
        const fetchedOrders = await api.getOrders(filters)

        // Sort orders by order_date (earliest first)
        orders.value = fetchedOrders.sort((a, b) => {
          const dateA = new Date(a.order_date)
          const dateB = new Date(b.order_date)
          return dateA - dateB
        })
      } catch (err) {
        error.value = 'Failed to load orders: ' + err.message
      } finally {
        loading.value = false
      }
    }

    const loadRestockingOrders = async () => {
      try {
        restockingLoading.value = true
        restockingError.value = null
        const fetched = await api.getRestockingOrders()
        // Newest submission first; invalid dates sort last.
        const time = (o) => {
          const d = new Date(o.submitted_date)
          return isNaN(d.getTime()) ? 0 : d.getTime()
        }
        restockingOrders.value = [...fetched].sort((a, b) => time(b) - time(a))
      } catch (err) {
        restockingError.value = t('restocking.loadFailed')
        console.error('Restocking orders load error:', err)
      } finally {
        restockingLoading.value = false
      }
    }

    // Costs are stored in USD; convert for display in the selected currency.
    const formatUsd = (amount) => formatCurrencyWithDecimals(amount, currentCurrency.value, 2)

    // Watch for filter changes and reload data
    watch([selectedPeriod, selectedLocation, selectedCategory, selectedStatus], () => {
      loadOrders()
    })

    const getOrdersByStatus = (status) => {
      return orders.value.filter(order => order.status === status)
    }

    const getOrderStatusClass = (status) => {
      const statusMap = {
        'Delivered': 'success',
        'Shipped': 'info',
        'Processing': 'warning',
        'Backordered': 'danger'
      }
      return statusMap[status] || 'info'
    }

    const formatDate = (dateString) => {
      const { currentLocale } = useI18n()
      const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
      const date = new Date(dateString)
      if (isNaN(date.getTime())) return '-'
      return date.toLocaleDateString(locale, {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    onMounted(() => {
      loadOrders()
      loadRestockingOrders()
    })

    return {
      t,
      loading,
      error,
      orders,
      restockingOrders,
      restockingLoading,
      restockingError,
      formatUsd,
      getOrdersByStatus,
      getOrderStatusClass,
      formatDate,
      currencySymbol,
      translateProductName,
      translateCustomerName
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

/* Card header: title with count pill, optional subtitle below */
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

.card-heading .card-title {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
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

/* Fixed table layout to prevent column shifting; min-width keeps columns
   legible on narrow screens (the container scrolls horizontally instead) */
.orders-table {
  table-layout: fixed;
  width: 100%;
}

.submitted-table {
  min-width: 920px;
}

.all-orders-table {
  min-width: 980px;
}

/* Column widths */
.col-order-number { width: 140px; }
.col-customer { width: 180px; }
.col-items { width: 180px; }
.col-status { width: 136px; }
.col-date { width: 140px; }
.col-value { width: 132px; }
.col-lead { width: 112px; }

/* Order IDs in mono */
.cell-code {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.8125rem;
  font-weight: 500;
  color: var(--text);
  white-space: nowrap;
}

.num.strong {
  color: var(--text);
  font-weight: 600;
}

.mono {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

/* Expandable item list (native <details>) */
.items-details {
  position: relative;
}

.items-summary {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  cursor: pointer;
  color: var(--accent);
  font-weight: 600;
  list-style: none;
  user-select: none;
  border-radius: var(--radius-sm);
  transition: color var(--dur-fast) var(--ease);
}

.items-summary::-webkit-details-marker {
  display: none;
}

/* CSS chevron that rotates when the details element is open */
.items-summary::before {
  content: '';
  width: 6px;
  height: 6px;
  border-right: 1.5px solid currentColor;
  border-bottom: 1.5px solid currentColor;
  transform: rotate(-45deg);
  transition: transform var(--dur) var(--ease);
}

.items-details[open] .items-summary::before {
  transform: rotate(45deg);
}

.items-summary:hover {
  color: var(--accent-hover);
}

.items-summary:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px var(--accent-ring);
}

/* Dropdown panel */
.items-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  z-index: 10;
  margin-top: var(--space-2);
  min-width: 280px;
  max-width: 400px;
  padding: var(--space-2);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-md);
}

.item-entry {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: var(--space-2) var(--space-3);
  border-bottom: 1px solid var(--border);
}

.item-entry:last-child {
  border-bottom: none;
}

.item-name {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text);
  white-space: normal;
}

.item-meta {
  font-size: 0.75rem;
  color: var(--text-3);
}

@media (max-width: 640px) {
  .items-dropdown {
    min-width: 240px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .items-summary,
  .items-summary::before {
    transition: none;
  }
}
</style>
