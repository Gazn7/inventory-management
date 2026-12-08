<template>
  <div class="spending">
    <div class="page-header">
      <h2>{{ t('finance.title') }}</h2>
      <p>{{ t('finance.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <!-- Revenue & Financial KPIs (global .stats-grid / .stat-card) -->
      <div class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('finance.totalRevenue') }}</div>
          <div class="stat-value">{{ formatCurrency(revenueMetrics.totalRevenue) }}</div>
          <div class="stat-meta stat-change positive">
            <svg class="change-icon" viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M8 13V3M4 7l4-4 4 4" />
            </svg>
            <span>{{ t('finance.fromOrders', { count: revenueMetrics.orderCount }) }}</span>
          </div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('finance.totalCosts') }}</div>
          <div class="stat-value">{{ formatCurrency(totalCosts) }}</div>
          <div class="stat-meta">{{ t('finance.costBreakdown') }}</div>
        </div>
        <!-- Profit card tone follows the sign of net profit (presentation only) -->
        <div class="stat-card" :class="netProfit >= 0 ? 'success' : 'danger'">
          <div class="stat-label">{{ t('finance.netProfit') }}</div>
          <div class="stat-value">{{ formatCurrency(netProfit) }}</div>
          <div class="stat-meta"><span class="mono">{{ profitMargin }}%</span> {{ t('finance.margin') }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('finance.avgOrderValue') }}</div>
          <div class="stat-value">{{ formatCurrency(revenueMetrics.avgOrderValue) }}</div>
          <div class="stat-meta">{{ t('finance.perOrderRevenue') }}</div>
        </div>
      </div>

      <div class="finance-grid">
        <!-- Monthly Revenue vs Cost Chart -->
        <div class="card chart-card">
          <div class="card-header">
            <h3 class="card-title">{{ t('finance.revenueVsCosts.title') }}</h3>
            <div class="chart-legend">
              <span class="legend-item"><span class="legend-dot revenue-color"></span>{{ t('finance.revenueVsCosts.revenue') }}</span>
              <span class="legend-item"><span class="legend-dot cost-color"></span>{{ t('finance.revenueVsCosts.costs') }}</span>
            </div>
          </div>
          <div class="chart-container">
            <div class="bar-chart">
              <div class="y-axis">
                <span>{{ currencySymbol }}{{ maxRevenueValue }}K</span>
                <span>{{ currencySymbol }}{{ Math.round(maxRevenueValue * 0.75) }}K</span>
                <span>{{ currencySymbol }}{{ Math.round(maxRevenueValue * 0.5) }}K</span>
                <span>{{ currencySymbol }}{{ Math.round(maxRevenueValue * 0.25) }}K</span>
                <span>{{ currencySymbol }}0</span>
              </div>
              <!-- grid-4: four equal intervals match the 5 y-axis ticks above -->
              <div class="chart-area grid-4">
                <div v-for="month in monthlyRevenue" :key="month.month" class="bar-group">
                  <div class="revenue-bars">
                    <div
                      class="revenue-bar has-tip"
                      role="img"
                      :style="{ height: getRevenueBarHeight(month.revenue) + '%' }"
                      :data-tip="`Revenue: ${currencySymbol}${month.revenue.toLocaleString()}`"
                      :aria-label="`Revenue: ${currencySymbol}${month.revenue.toLocaleString()}`"
                    ></div>
                    <div
                      class="cost-bar has-tip"
                      role="img"
                      :style="{ height: getRevenueBarHeight(month.costs) + '%' }"
                      :data-tip="`Costs: ${currencySymbol}${month.costs.toLocaleString()}`"
                      :aria-label="`Costs: ${currencySymbol}${month.costs.toLocaleString()}`"
                    ></div>
                  </div>
                  <span class="bar-label">{{ translateMonth(month.month) }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Monthly Cost Flow Chart -->
        <div class="card chart-card">
          <div class="card-header">
            <h3 class="card-title">{{ t('finance.monthlyCostFlow.title') }}</h3>
            <div class="chart-legend">
              <span class="legend-item"><span class="legend-dot procurement"></span>{{ t('finance.monthlyCostFlow.procurement') }}</span>
              <span class="legend-item"><span class="legend-dot operational"></span>{{ t('finance.monthlyCostFlow.operational') }}</span>
              <span class="legend-item"><span class="legend-dot labor"></span>{{ t('finance.monthlyCostFlow.labor') }}</span>
              <span class="legend-item"><span class="legend-dot overhead"></span>{{ t('finance.monthlyCostFlow.overhead') }}</span>
            </div>
          </div>
          <div class="chart-container">
            <div class="bar-chart">
              <div class="y-axis">
                <span>{{ currencySymbol }}25K</span>
                <span>{{ currencySymbol }}20K</span>
                <span>{{ currencySymbol }}15K</span>
                <span>{{ currencySymbol }}10K</span>
                <span>{{ currencySymbol }}5K</span>
                <span>{{ currencySymbol }}0</span>
              </div>
              <!-- grid-5: five equal intervals match the 6 y-axis ticks above -->
              <div class="chart-area grid-5">
                <div v-for="month in monthlySpending" :key="month.month" class="bar-group">
                  <div class="stacked-bar" @click="showCostDetail(month)">
                    <div
                      class="bar-segment procurement has-tip"
                      role="img"
                      :style="{ height: getBarHeight(month.procurement) + '%' }"
                      :data-tip="`Procurement: ${currencySymbol}${month.procurement.toLocaleString()}`"
                      :aria-label="`Procurement: ${currencySymbol}${month.procurement.toLocaleString()}`"
                    ></div>
                    <div
                      class="bar-segment operational has-tip"
                      role="img"
                      :style="{ height: getBarHeight(month.operational) + '%' }"
                      :data-tip="`Operational: ${currencySymbol}${month.operational.toLocaleString()}`"
                      :aria-label="`Operational: ${currencySymbol}${month.operational.toLocaleString()}`"
                    ></div>
                    <div
                      class="bar-segment labor has-tip"
                      role="img"
                      :style="{ height: getBarHeight(month.labor) + '%' }"
                      :data-tip="`Labor: ${currencySymbol}${month.labor.toLocaleString()}`"
                      :aria-label="`Labor: ${currencySymbol}${month.labor.toLocaleString()}`"
                    ></div>
                    <div
                      class="bar-segment overhead has-tip"
                      role="img"
                      :style="{ height: getBarHeight(month.overhead) + '%' }"
                      :data-tip="`Overhead: ${currencySymbol}${month.overhead.toLocaleString()}`"
                      :aria-label="`Overhead: ${currencySymbol}${month.overhead.toLocaleString()}`"
                    ></div>
                  </div>
                  <span class="bar-label">{{ translateMonth(month.month) }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="two-column-grid">
          <!-- Category Spending Breakdown -->
          <div class="card">
            <div class="card-header">
              <h3 class="card-title">{{ t('finance.categorySpending.title') }}</h3>
            </div>
            <div class="category-list">
              <div v-for="category in categorySpending" :key="category.category" class="category-item">
                <div class="category-info">
                  <div class="category-name">{{ translateCategory(category.category) }}</div>
                  <div class="category-amount">{{ currencySymbol }}{{ category.amount.toLocaleString() }}</div>
                </div>
                <div class="category-bar-container">
                  <div class="category-bar" :style="{ width: category.percentage + '%' }"></div>
                </div>
                <div class="category-meta">
                  <span class="percentage"><span class="mono">{{ category.percentage }}%</span> {{ t('finance.categorySpending.ofTotal') }}</span>
                  <!-- Trend badge: success for increase, danger for decrease, neutral for flat (same rule as before) -->
                  <span
                    class="badge change"
                    :class="category.change > 0 ? 'success' : (category.change < 0 ? 'danger' : 'neutral')"
                  >
                    {{ category.change > 0 ? '+' : '' }}{{ category.change }}%
                  </span>
                </div>
              </div>
            </div>
          </div>

          <!-- Recent Transactions -->
          <div class="card transactions-card">
            <div class="card-header">
              <h3 class="card-title">{{ t('finance.transactions.title') }}</h3>
            </div>
            <div class="table-container transactions-table-container">
              <table class="transactions-table">
                <thead>
                  <tr>
                    <th>{{ t('finance.transactions.id') }}</th>
                    <th>{{ t('finance.transactions.description') }}</th>
                    <th>{{ t('finance.transactions.vendor') }}</th>
                    <th>{{ t('finance.transactions.date') }}</th>
                    <th class="num">{{ t('finance.transactions.amount') }}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="transaction in recentTransactions"
                    :key="transaction.id"
                    class="clickable-row"
                    @click="handleTransactionClick(transaction)"
                  >
                    <td class="transaction-id">{{ transaction.id.toString().padStart(3, '0') }}</td>
                    <td class="transaction-description">{{ transaction.description }}</td>
                    <td class="transaction-vendor">{{ transaction.vendor }}</td>
                    <td class="transaction-date">{{ formatDateShort(transaction.date) }}</td>
                    <td class="transaction-amount num">{{ currencySymbol }}{{ transaction.amount.toLocaleString() }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <CostDetailModal
      :is-open="showCostModal"
      :cost-data="selectedCostData"
      @close="showCostModal = false"
    />
  </div>
</template>

<script>
import { ref, onMounted, watch, computed } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'
import { formatCurrency as formatCurrencyUtil } from '../utils/currency'
import CostDetailModal from '../components/CostDetailModal.vue'

export default {
  name: 'Spending',
  components: {
    CostDetailModal
  },
  setup() {
    const { t, currentCurrency } = useI18n()
    const loading = ref(true)
    const error = ref(null)
    const allMonthlySpending = ref([])
    const allCategorySpending = ref([])
    const allTransactions = ref([])
    const summaryData = ref({})
    const allOrders = ref([])

    // Modal state
    const showCostModal = ref(false)
    const selectedCostData = ref(null)

    // Use shared filters
    const { selectedPeriod, getCurrentFilters } = useFilters()

    // Monthly spending chart always shows all months (not filtered)
    const monthlySpending = computed(() => {
      return allMonthlySpending.value
    })

    // Filtered monthly spending for summary calculations only
    const filteredMonthlySpending = computed(() => {
      if (selectedPeriod.value === 'all') {
        return allMonthlySpending.value
      }

      // Extract month name from YYYY-MM format
      const monthMap = {
        '01': 'Jan', '02': 'Feb', '03': 'Mar', '04': 'Apr',
        '05': 'May', '06': 'Jun', '07': 'Jul', '08': 'Aug',
        '09': 'Sep', '10': 'Oct', '11': 'Nov', '12': 'Dec'
      }
      const selectedMonth = monthMap[selectedPeriod.value.split('-')[1]]
      return allMonthlySpending.value.filter(m => m.month === selectedMonth)
    })

    const categorySpending = computed(() => {
      return allCategorySpending.value
    })

    const recentTransactions = computed(() => {
      if (selectedPeriod.value === 'all') {
        return allTransactions.value
      }
      // Filter transactions by selected month
      return allTransactions.value.filter(t => {
        const transactionMonth = new Date(t.date).toISOString().slice(0, 7)
        return transactionMonth === selectedPeriod.value
      })
    })

    const summary = computed(() => {
      // Recalculate summary based on filteredMonthlySpending (not the chart data)
      if (filteredMonthlySpending.value.length === 0) {
        return summaryData.value
      }

      const totals = filteredMonthlySpending.value.reduce((acc, month) => ({
        procurement: acc.procurement + month.procurement,
        operational: acc.operational + month.operational,
        labor: acc.labor + month.labor,
        overhead: acc.overhead + month.overhead
      }), { procurement: 0, operational: 0, labor: 0, overhead: 0 })

      return {
        total_procurement_cost: totals.procurement,
        total_operational_cost: totals.operational,
        total_labor_cost: totals.labor,
        total_overhead: totals.overhead,
        procurement_change: summaryData.value.procurement_change || 0,
        operational_change: summaryData.value.operational_change || 0,
        labor_change: summaryData.value.labor_change || 0,
        overhead_change: summaryData.value.overhead_change || 0
      }
    })

    // Filtered orders based on selected period
    const filteredOrders = computed(() => {
      if (selectedPeriod.value === 'all') {
        return allOrders.value
      }

      // Filter orders by selected month
      return allOrders.value.filter(order => {
        const orderMonth = new Date(order.order_date).toISOString().slice(0, 7)
        return orderMonth === selectedPeriod.value
      })
    })

    // Revenue metrics from filtered orders
    const revenueMetrics = computed(() => {
      const totalRevenue = filteredOrders.value.reduce((sum, order) => sum + (order.total_value || 0), 0)
      const orderCount = filteredOrders.value.length
      const avgOrderValue = orderCount > 0 ? totalRevenue / orderCount : 0

      return {
        totalRevenue,
        orderCount,
        avgOrderValue,
        revenueGrowth: 15.3 // Placeholder - could calculate from historical data
      }
    })

    // Total costs from summary
    const totalCosts = computed(() => {
      return summary.value.total_procurement_cost +
             summary.value.total_operational_cost +
             summary.value.total_labor_cost +
             summary.value.total_overhead
    })

    // Net profit
    const netProfit = computed(() => {
      return revenueMetrics.value.totalRevenue - totalCosts.value
    })

    // Profit margin percentage
    const profitMargin = computed(() => {
      if (revenueMetrics.value.totalRevenue === 0) return 0
      return ((netProfit.value / revenueMetrics.value.totalRevenue) * 100).toFixed(1)
    })

    // Monthly revenue data for chart
    const monthlyRevenue = computed(() => {
      const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

      // Initialize all months
      const revenueByMonth = monthNames.map(month => ({
        month,
        revenue: 0,
        costs: 0
      }))

      // Calculate revenue from orders
      allOrders.value.forEach(order => {
        const orderDate = new Date(order.order_date)
        const monthIndex = orderDate.getMonth()
        if (monthIndex >= 0 && monthIndex < 12) {
          revenueByMonth[monthIndex].revenue += order.total_value || 0
        }
      })

      // Add costs from spending data
      allMonthlySpending.value.forEach(spending => {
        const monthIndex = monthNames.indexOf(spending.month)
        if (monthIndex >= 0) {
          revenueByMonth[monthIndex].costs = spending.procurement + spending.operational + spending.labor + spending.overhead
        }
      })

      return revenueByMonth
    })

    // Max value for chart scaling
    const maxRevenueValue = computed(() => {
      const maxRevenue = Math.max(...monthlyRevenue.value.map(m => m.revenue))
      const maxCost = Math.max(...monthlyRevenue.value.map(m => m.costs))
      const max = Math.max(maxRevenue, maxCost)
      return Math.ceil(max / 1000) // Return in K
    })

    const loadData = async () => {
      try {
        loading.value = true
        const [summaryRes, monthlyRes, categoryRes, transactionsRes, ordersRes] = await Promise.all([
          api.getSpendingSummary(),
          api.getMonthlySpending(),
          api.getCategorySpending(),
          api.getTransactions(),
          api.getOrders()
        ])

        summaryData.value = summaryRes
        allMonthlySpending.value = monthlyRes
        allCategorySpending.value = categoryRes
        allTransactions.value = transactionsRes
        allOrders.value = ordersRes
      } catch (err) {
        error.value = 'Failed to load financial data: ' + err.message
      } finally {
        loading.value = false
      }
    }

    // Watch for period filter changes
    watch([selectedPeriod], () => {
      // Data will automatically update via computed properties
    })

    const formatCurrency = (value) => {
      return formatCurrencyUtil(value, currentCurrency.value)
    }

    const currencySymbol = computed(() => {
      return currentCurrency.value === 'JPY' ? '¥' : '$'
    })

    const getBarHeight = (value) => {
      const maxValue = 25000
      return (value / maxValue) * 100
    }

    const getRevenueBarHeight = (value) => {
      const maxValue = maxRevenueValue.value * 1000
      return (value / maxValue) * 100
    }

    const formatDate = (dateString) => {
      return new Date(dateString).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric'
      })
    }

    const formatDateShort = (dateString) => {
      const date = new Date(dateString)
      const month = (date.getMonth() + 1).toString().padStart(2, '0')
      const day = date.getDate().toString().padStart(2, '0')
      const year = date.getFullYear().toString().slice(-2)
      return `${month}/${day}/${year}`
    }

    const translateMonth = (month) => {
      const monthMap = {
        'Jan': t('months.jan'),
        'Feb': t('months.feb'),
        'Mar': t('months.mar'),
        'Apr': t('months.apr'),
        'May': t('months.may'),
        'Jun': t('months.jun'),
        'Jul': t('months.jul'),
        'Aug': t('months.aug'),
        'Sep': t('months.sep'),
        'Oct': t('months.oct'),
        'Nov': t('months.nov'),
        'Dec': t('months.dec')
      }
      return monthMap[month] || month
    }

    const translateCategory = (category) => {
      // First try spending categories
      const spendingCategoryMap = {
        'Raw Materials': t('spendingCategories.rawMaterials'),
        'Components': t('spendingCategories.components'),
        'Equipment': t('spendingCategories.equipment'),
        'Consumables': t('spendingCategories.consumables')
      }

      // Then try product categories
      const productCategoryMap = {
        'Circuit Boards': t('categories.circuitBoards'),
        'Sensors': t('categories.sensors'),
        'Actuators': t('categories.actuators'),
        'Controllers': t('categories.controllers'),
        'Power Supplies': t('categories.powerSupplies')
      }

      return spendingCategoryMap[category] || productCategoryMap[category] || category
    }

    const handleTransactionClick = (transaction) => {
      console.log('Transaction clicked:', transaction)
      alert(`Transaction Details:\n\nID: ${transaction.id}\nDescription: ${transaction.description}\nVendor: ${transaction.vendor}\nDate: ${formatDateShort(transaction.date)}\nAmount: $${transaction.amount.toLocaleString()}`)
    }

    const showCostDetail = (monthData) => {
      selectedCostData.value = monthData
      showCostModal.value = true
    }

    onMounted(loadData)

    return {
      t,
      loading,
      error,
      summary,
      monthlySpending,
      categorySpending,
      recentTransactions,
      revenueMetrics,
      totalCosts,
      netProfit,
      profitMargin,
      monthlyRevenue,
      maxRevenueValue,
      formatCurrency,
      currencySymbol,
      getBarHeight,
      getRevenueBarHeight,
      formatDate,
      formatDateShort,
      translateMonth,
      translateCategory,
      handleTransactionClick,
      showCostModal,
      selectedCostData,
      showCostDetail,
      Math
    }
  }
}
</script>

<style scoped>
/* Card, stat-card, table, badge, loading and error looks come from the global
   classes in App.vue. Only page-specific layout and chart styling lives here. */

.mono {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

/* ---------- KPI footnotes ---------- */
.stat-meta {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  margin-top: var(--space-2);
  font-size: 0.8125rem;
  font-weight: 500;
  color: var(--text-3);
}

.stat-change.positive {
  color: var(--success);
  font-weight: 600;
}

.change-icon {
  flex-shrink: 0;
}

/* ---------- Page layout ---------- */
.finance-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--space-6);
}

.two-column-grid {
  display: grid;
  /* Transactions table (right) needs more room than the category list (left) */
  grid-template-columns: minmax(0, 2fr) minmax(0, 3fr);
  gap: var(--space-6);
  align-items: start;
}

/* Grid gap owns the spacing; drop the global .card bottom margin inside grids */
.finance-grid .card {
  margin-bottom: 0;
}

/* ---------- Chart cards ---------- */
.chart-card .card-header {
  flex-wrap: wrap;
  gap: var(--space-3);
}

.chart-legend {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2) var(--space-4);
  font-size: 0.8125rem;
}

.legend-item {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  color: var(--text-3);
  font-weight: 500;
}

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: 2px;
}

/* Series colors follow the spec chart palette order */
.legend-dot.revenue-color,
.revenue-bar,
.legend-dot.procurement,
.bar-segment.procurement { background: var(--chart-1); }

.legend-dot.cost-color,
.cost-bar,
.legend-dot.operational,
.bar-segment.operational { background: var(--chart-2); }

.legend-dot.labor,
.bar-segment.labor { background: var(--chart-3); }

.legend-dot.overhead,
.bar-segment.overhead { background: var(--chart-4); }

.chart-container {
  padding-top: var(--space-2);
}

.bar-chart {
  display: flex;
  gap: var(--space-3);
  height: 320px;
}

/* Y-axis ticks are zero-height flex items so each label is vertically centred
   on its gridline. Bottom padding equals the x-axis label band (32px) so the
   "0" tick lines up with the bar baseline. */
.y-axis {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-width: 40px;
  padding-bottom: var(--space-8);
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 500;
  font-variant-numeric: tabular-nums;
  color: var(--chart-axis);
}

.y-axis span {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  height: 0;
  line-height: 1;
  white-space: nowrap;
}

.chart-area {
  position: relative;
  flex: 1;
  min-width: 0;
  display: flex;
  justify-content: space-around;
  gap: var(--space-2);
}

/* Horizontal gridlines drawn behind the bars. The background tile size divides
   the plot height into the same number of intervals as the y-axis ticks; the
   bottom border is the baseline. */
.chart-area::before {
  content: '';
  position: absolute;
  top: 0;
  right: 0;
  bottom: var(--space-8);
  left: 0;
  background-image: linear-gradient(to bottom, var(--chart-grid) 1px, transparent 1px);
  background-size: 100% 25%;
  border-bottom: 1px solid var(--border-strong);
  pointer-events: none;
}

.chart-area.grid-5::before {
  background-size: 100% 20%;
}

.bar-group {
  position: relative;
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* Plot column: fills the space above the 32px label band; bar heights are
   percentages of this box (unchanged chart math). */
.revenue-bars {
  flex: 1;
  min-height: 0;
  width: 100%;
  max-width: 56px;
  display: flex;
  justify-content: center;
  align-items: flex-end;
  gap: var(--space-1);
}

.revenue-bar,
.cost-bar {
  flex: 1;
  max-width: 20px;
  min-height: 4px;
  border-radius: 4px 4px 0 0;
  cursor: pointer;
  transition: opacity var(--dur-fast) var(--ease);
}

.revenue-bar:hover,
.cost-bar:hover {
  opacity: 0.85;
}

.stacked-bar {
  flex: 1;
  min-height: 0;
  width: 100%;
  max-width: 40px;
  display: flex;
  flex-direction: column-reverse;
  align-items: stretch;
  cursor: pointer;
  transition: opacity var(--dur-fast) var(--ease);
}

.stacked-bar:hover {
  opacity: 0.9;
}

.bar-segment {
  display: block;
  width: 100%;
  /* 1px surface-coloured seam between stacked segments */
  box-shadow: inset 0 -1px 0 var(--surface);
}

.bar-segment:first-child {
  box-shadow: none;
}

/* column-reverse: last DOM child is the visual top of the stack */
.bar-segment:last-child {
  border-radius: 4px 4px 0 0;
}

.bar-label {
  display: flex;
  align-items: center;
  height: var(--space-8);
  font-size: 11px;
  font-weight: 500;
  color: var(--chart-axis);
  white-space: nowrap;
}

/* Dark pill tooltip driven by the data-tip attribute */
.has-tip {
  position: relative;
}

.has-tip::after {
  content: attr(data-tip);
  position: absolute;
  left: 50%;
  bottom: calc(100% + 6px);
  z-index: 10;
  padding: var(--space-1) var(--space-2);
  background: var(--sidebar-bg);
  color: #fff;
  border-radius: var(--radius-sm);
  box-shadow: var(--shadow-md);
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 500;
  line-height: 1.4;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
  pointer-events: none;
  opacity: 0;
  transform: translate(-50%, 4px);
  transition: opacity var(--dur-fast) var(--ease), transform var(--dur-fast) var(--ease);
}

.has-tip:hover::after {
  opacity: 1;
  transform: translate(-50%, 0);
}

/* ---------- Category spending ---------- */
.category-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-5);
}

.category-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.category-info {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: var(--space-3);
}

.category-name {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text);
}

.category-amount {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.9375rem;
  font-weight: 600;
  color: var(--text);
  white-space: nowrap;
}

.category-bar-container {
  width: 100%;
  height: 6px;
  background: var(--neutral-soft);
  border-radius: var(--radius-pill);
  overflow: hidden;
}

.category-bar {
  height: 100%;
  background: var(--accent);
  border-radius: var(--radius-pill);
  transition: width 600ms var(--ease);
}

.category-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-3);
  font-size: 0.8125rem;
}

.percentage {
  color: var(--text-3);
}

.badge.change {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

/* ---------- Transactions ---------- */
.transactions-card {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.transactions-table-container {
  max-height: 400px;
  overflow-y: auto;
}

.transactions-table thead th {
  position: sticky;
  top: 0;
  z-index: 1;
  background: var(--surface-muted);
}

.transactions-table tbody tr {
  cursor: pointer;
}

.transaction-id,
.transaction-date {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.8125rem;
  color: var(--text-3);
  white-space: nowrap;
}

.transaction-description {
  color: var(--text);
  font-weight: 500;
}

.transaction-vendor {
  color: var(--text-3);
}

.transaction-amount {
  font-weight: 600;
  color: var(--text);
  white-space: nowrap;
}

/* ---------- Responsive ---------- */
@media (max-width: 1200px) {
  .two-column-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 900px) {
  .bar-chart {
    height: 280px;
  }
}

@media (max-width: 640px) {
  .bar-chart {
    height: 240px;
    gap: var(--space-2);
  }

  .y-axis {
    min-width: 32px;
  }

  .chart-area {
    gap: var(--space-1);
  }

  .revenue-bars {
    gap: 2px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .revenue-bar,
  .cost-bar,
  .stacked-bar,
  .category-bar,
  .has-tip::after {
    transition: none;
  }
}
</style>
