<template>
  <div class="dashboard">
    <div class="page-header">
      <h2>{{ t('dashboard.title') }}</h2>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else class="dashboard-body">
      <!-- Key Performance Indicators -->
      <section class="dashboard-section">
        <h3 class="section-title">{{ t('dashboard.kpi.title') }}</h3>
        <div class="stats-grid kpi-grid">
          <div class="stat-card kpi-card">
            <div class="stat-label">{{ t('dashboard.kpi.inventoryTurnover') }}</div>
            <div class="stat-value">4.2</div>
            <div class="kpi-goal">
              <span>{{ t('dashboard.kpi.goal') }}:</span>
              <span class="kpi-goal-value">4.5</span>
              <span class="kpi-delta">-6.67%</span>
            </div>
            <div class="kpi-progress-bar">
              <div class="kpi-progress" style="width: 93.33%"></div>
            </div>
          </div>

          <div class="stat-card kpi-card">
            <div class="stat-label">{{ t('dashboard.kpi.ordersFulfilled') }}</div>
            <div class="stat-value">{{ ordersData.fulfilled }}</div>
            <div class="kpi-goal">
              <span>{{ t('dashboard.kpi.goal') }}:</span>
              <span class="kpi-goal-value">{{ ordersData.goal }}</span>
              <span class="kpi-delta">{{ calculatePercentage(ordersData.fulfilled, ordersData.goal) }}%</span>
            </div>
            <div class="kpi-progress-bar">
              <div class="kpi-progress" :style="{ width: calculatePercentage(ordersData.fulfilled, ordersData.goal) + '%' }"></div>
            </div>
          </div>

          <div class="stat-card kpi-card">
            <div class="stat-label">{{ t('dashboard.kpi.orderFillRate') }}</div>
            <div class="stat-value">{{ fillRate }}%</div>
            <div class="kpi-goal">
              <span>{{ t('dashboard.kpi.goal') }}:</span>
              <span class="kpi-goal-value">95%</span>
              <span class="kpi-delta">{{ fillRate - 95 > 0 ? '+' : '' }}{{ (fillRate - 95).toFixed(2) }}%</span>
            </div>
            <div class="kpi-progress-bar">
              <div class="kpi-progress success" :style="{ width: (fillRate / 95 * 100) + '%' }"></div>
            </div>
          </div>

          <!-- Revenue values are the widest; this card may span 2 columns at narrower widths (see styles) -->
          <div class="stat-card kpi-card kpi-card-wide">
            <div class="stat-label">{{ t(selectedPeriod === 'all' ? 'dashboard.kpi.revenueYTD' : 'dashboard.kpi.revenueMTD') }}</div>
            <div class="stat-value">{{ formatCurrency(Math.round(summary.total_orders_value), selectedCurrency) }}</div>
            <div class="kpi-goal">
              <span>{{ t('dashboard.kpi.goal') }}:</span>
              <span class="kpi-goal-value">{{ formatCurrency(revenueGoal, selectedCurrency) }}</span>
              <span class="kpi-delta">{{ summary.total_orders_value > revenueGoal ? '+' : '' }}{{ ((summary.total_orders_value / revenueGoal - 1) * 100).toFixed(1) }}%</span>
            </div>
            <div class="kpi-progress-bar">
              <div class="kpi-progress" :style="{ width: Math.min((summary.total_orders_value / revenueGoal * 100), 100) + '%' }"></div>
            </div>
          </div>

          <div class="stat-card kpi-card">
            <div class="stat-label">{{ t('dashboard.kpi.avgProcessingTime') }}</div>
            <div class="stat-value">2.8</div>
            <div class="kpi-goal">
              <span>{{ t('dashboard.kpi.goal') }}:</span>
              <span class="kpi-goal-value">3.0</span>
              <span class="kpi-delta">-6.67%</span>
            </div>
            <div class="kpi-progress-bar">
              <div class="kpi-progress success" style="width: 93.33%"></div>
            </div>
          </div>
        </div>
      </section>

      <!-- Summary Section -->
      <section class="dashboard-section">
        <h3 class="section-title">{{ t('dashboard.summary.title') }}</h3>

        <!-- Charts Grid: 2/3 + 1/3 on wide screens, single column at <=1200px -->
        <div class="overview-grid">
          <!-- Order Health Dashboard -->
          <div class="card chart-card order-health-card">
            <div class="card-header">
              <h3 class="card-title">{{ t('dashboard.orderHealth.title') }}</h3>
            </div>
            <div class="order-health-container">
              <!-- Left: Donut Chart -->
              <div class="order-health-chart">
                <!-- Segment colors come from CSS classes (chart palette tokens); geometry/dash math unchanged -->
                <svg viewBox="0 0 200 200" class="donut-svg-compact" role="img" :aria-label="t('dashboard.orderHealth.title')">
                  <circle cx="100" cy="100" r="65" fill="none" class="donut-track" stroke-width="25"/>
                  <circle cx="100" cy="100" r="65" fill="none" class="donut-seg seg-delivered" stroke-width="25"
                    :stroke-dasharray="`${getCircleSegment(statusData.delivered)} 408`"
                    stroke-dashoffset="0" transform="rotate(-90 100 100)"/>
                  <circle cx="100" cy="100" r="65" fill="none" class="donut-seg seg-shipped" stroke-width="25"
                    :stroke-dasharray="`${getCircleSegment(statusData.shipped)} 408`"
                    :stroke-dashoffset="`-${getCircleSegment(statusData.delivered)}`"
                    transform="rotate(-90 100 100)"/>
                  <circle cx="100" cy="100" r="65" fill="none" class="donut-seg seg-processing" stroke-width="25"
                    :stroke-dasharray="`${getCircleSegment(statusData.processing)} 408`"
                    :stroke-dashoffset="`-${getCircleSegment(statusData.delivered) + getCircleSegment(statusData.shipped)}`"
                    transform="rotate(-90 100 100)"/>
                  <circle cx="100" cy="100" r="65" fill="none" class="donut-seg seg-backordered" stroke-width="25"
                    :stroke-dasharray="`${getCircleSegment(statusData.backordered)} 408`"
                    :stroke-dashoffset="`-${getCircleSegment(statusData.delivered) + getCircleSegment(statusData.shipped) + getCircleSegment(statusData.processing)}`"
                    transform="rotate(-90 100 100)"/>
                  <text x="100" y="90" text-anchor="middle" class="donut-center-label">{{ t('dashboard.orderHealth.total') }}</text>
                  <text x="100" y="120" text-anchor="middle" class="donut-center-value">{{ orderHealthMetrics.totalOrders }}</text>
                </svg>
                <div class="donut-legend-compact">
                  <div class="legend-item-compact"><span class="legend-dot seg-delivered"></span>{{ t('status.delivered') }}</div>
                  <div class="legend-item-compact"><span class="legend-dot seg-shipped"></span>{{ t('status.shipped') }}</div>
                  <div class="legend-item-compact"><span class="legend-dot seg-processing"></span>{{ t('status.processing') }}</div>
                  <div class="legend-item-compact"><span class="legend-dot seg-backordered"></span>{{ t('status.backordered') }}</div>
                </div>
              </div>

              <!-- Right: Health Metrics -->
              <div class="order-health-metrics">
                <div class="health-metric">
                  <div class="health-metric-label">{{ t('dashboard.orderHealth.revenue') }}</div>
                  <div class="health-metric-value">{{ formatCurrency(orderHealthMetrics.totalValue, selectedCurrency) }}</div>
                </div>
                <div class="health-metric">
                  <div class="health-metric-label">{{ t('dashboard.orderHealth.avgOrderValue') }}</div>
                  <div class="health-metric-value">{{ formatCurrency(orderHealthMetrics.avgOrderValue, selectedCurrency) }}</div>
                </div>
                <div class="health-metric">
                  <div class="health-metric-label">{{ t('dashboard.orderHealth.onTimeRate') }}</div>
                  <div class="health-metric-value" :class="{ 'metric-good': orderHealthMetrics.onTimeRate >= 90, 'metric-warning': orderHealthMetrics.onTimeRate < 90 && orderHealthMetrics.onTimeRate >= 75, 'metric-bad': orderHealthMetrics.onTimeRate < 75 }">
                    {{ orderHealthMetrics.onTimeRate.toFixed(1) }}%
                  </div>
                </div>
                <div class="health-metric">
                  <div class="health-metric-label">{{ t('dashboard.orderHealth.avgFulfillmentDays') }}</div>
                  <div class="health-metric-value">{{ orderHealthMetrics.avgFulfillmentDays.toFixed(1) }}</div>
                </div>
              </div>
            </div>
          </div>

          <!-- Inventory by Category -->
          <div class="card chart-card category-card">
            <div class="card-header">
              <h3 class="card-title">{{ t('dashboard.inventoryValue.title') }}</h3>
            </div>
            <div class="horizontal-bar-chart" v-if="categoryData.length > 0">
              <div v-for="cat in categoryData" :key="cat.name" class="h-bar-item">
                <div class="h-bar-meta">
                  <span class="h-bar-label">{{ translateCategory(cat.name) }}</span>
                  <span class="h-bar-value">{{ selectedCurrency === 'JPY' ? formatCurrency(cat.value, selectedCurrency) : `$${(cat.value / 1000).toFixed(1)}K` }}</span>
                </div>
                <div class="h-bar-container">
                  <!-- Width math unchanged; bar fill now uses the chart palette via CSS instead of cat.color -->
                  <div class="h-bar" :style="{ width: (cat.value / maxCategoryValue * 100) + '%' }"></div>
                </div>
              </div>
            </div>
            <div v-else class="empty-state">{{ t('dashboard.inventoryShortages.noData') }}</div>
          </div>

          <!-- Inventory Shortages -->
          <div class="card chart-card full-width">
            <div class="card-header">
              <h3 class="card-title">
                {{ t('dashboard.inventoryShortages.title') }}
                <span class="count-pill">{{ backlogItems.length }}</span>
              </h3>
            </div>
            <div v-if="backlogItems.length === 0" class="empty-state no-backlog">
              <span class="success-icon-wrap">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" class="success-icon" aria-hidden="true">
                  <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
                </svg>
              </span>
              <p class="no-backlog-text">{{ t('dashboard.inventoryShortages.noShortages') }}</p>
            </div>
            <div v-else class="table-container">
              <table>
                <thead>
                  <tr>
                    <th>{{ t('dashboard.inventoryShortages.orderId') }}</th>
                    <th>{{ t('dashboard.inventoryShortages.sku') }}</th>
                    <th>{{ t('dashboard.inventoryShortages.itemName') }}</th>
                    <th class="num">{{ t('dashboard.inventoryShortages.quantityNeeded') }}</th>
                    <th class="num">{{ t('dashboard.inventoryShortages.quantityAvailable') }}</th>
                    <th>{{ t('dashboard.inventoryShortages.shortage') }}</th>
                    <th>{{ t('dashboard.inventoryShortages.daysDelayed') }}</th>
                    <th>{{ t('dashboard.inventoryShortages.priority') }}</th>
                    <th class="col-actions">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="item in backlogItems"
                    :key="item.id"
                  >
                    <td @click="showBacklogDetail(item)" class="is-clickable cell-mono cell-strong">{{ item.order_id }}</td>
                    <td @click="showBacklogDetail(item)" class="is-clickable cell-mono">{{ item.item_sku }}</td>
                    <td @click="showBacklogDetail(item)" class="is-clickable cell-strong cell-name">{{ translateProductName(item.item_name) }}</td>
                    <td @click="showBacklogDetail(item)" class="is-clickable num">{{ item.quantity_needed }}</td>
                    <td @click="showBacklogDetail(item)" class="is-clickable num">{{ item.quantity_available }}</td>
                    <td @click="showBacklogDetail(item)" class="is-clickable">
                      <span class="badge danger badge-num">
                        {{ Math.abs(item.quantity_needed - item.quantity_available) }} {{ t('dashboard.inventoryShortages.unitsShort') }}
                      </span>
                    </td>
                    <td @click="showBacklogDetail(item)" class="is-clickable">
                      <!-- Same threshold as before (> 7 days = critical); color now via token classes -->
                      <span :class="['delay', item.days_delayed > 7 ? 'delay-critical' : 'delay-warning']">
                        {{ item.days_delayed }} {{ t('dashboard.inventoryShortages.days') }}
                      </span>
                    </td>
                    <td @click="showBacklogDetail(item)" class="is-clickable">
                      <span :class="['badge', item.priority]">
                        {{ translatePriority(item.priority) }}
                      </span>
                    </td>
                    <td class="col-actions">
                      <button
                        v-if="!item.purchase_order_id"
                        @click.stop="openPOModal(item)"
                        class="btn btn-sm btn-primary po-button"
                      >
                        Create PO
                      </button>
                      <button
                        v-else
                        @click.stop="viewPO(item)"
                        class="btn btn-sm btn-secondary po-button"
                      >
                        View PO
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Top Products Table -->
          <div class="card chart-card full-width">
            <div class="card-header">
              <h3 class="card-title">{{ t('dashboard.topProducts.title') }}</h3>
            </div>
            <div class="table-container">
              <table>
                <thead>
                  <tr>
                    <th>{{ t('dashboard.topProducts.product') }}</th>
                    <th>{{ t('dashboard.topProducts.sku') }}</th>
                    <th>{{ t('dashboard.topProducts.category') }}</th>
                    <th class="num">{{ t('dashboard.topProducts.unitsOrdered') }}</th>
                    <th class="num">{{ t('dashboard.topProducts.revenue') }}</th>
                    <th>{{ t('dashboard.topProducts.firstOrder') }}</th>
                    <th>{{ t('dashboard.topProducts.stockStatus') }}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="item in topProducts"
                    :key="item.sku"
                    class="clickable-row"
                    @click="showProductDetail(item)"
                  >
                    <td class="cell-strong">{{ translateProductName(item.name) }}</td>
                    <td class="cell-mono">{{ item.sku }}</td>
                    <td>{{ translateCategory(item.category) }}</td>
                    <td class="num">{{ item.unitsOrdered }}</td>
                    <td class="num cell-strong">{{ formatCurrency(item.revenue, selectedCurrency) }}</td>
                    <td class="cell-date">{{ formatDate(item.firstOrderDate) }}</td>
                    <td>
                      <span :class="['badge', getStockBadge(item.stockLevel)]">
                        {{ translateStockLevel(item.stockLevel) }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </section>
    </div>

    <ProductDetailModal
      :is-open="showProductModal"
      :product="selectedProduct"
      @close="showProductModal = false"
    />

    <BacklogDetailModal
      :is-open="showBacklogModal"
      :backlog-item="selectedBacklogItem"
      @close="showBacklogModal = false"
    />

    <PurchaseOrderModal
      :is-open="showPOModal"
      :backlog-item="selectedBacklogForPO"
      :mode="poModalMode"
      @close="showPOModal = false"
      @po-created="handlePOCreated"
    />
  </div>
</template>

<script>
import { ref, onMounted, computed, watch } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'
import { formatCurrency } from '../utils/currency'
import ProductDetailModal from '../components/ProductDetailModal.vue'
import BacklogDetailModal from '../components/BacklogDetailModal.vue'

export default {
  name: 'Dashboard',
  components: {
    ProductDetailModal,
    BacklogDetailModal,
  },
  setup() {
    const { t, currentCurrency, translateProductName, translateWarehouse } = useI18n()
    const loading = ref(true)
    const error = ref(null)
    const summary = ref({})
    const allOrders = ref([])
    const inventoryItems = ref([])

    // Modal state
    const showProductModal = ref(false)
    const selectedProduct = ref(null)
    const showBacklogModal = ref(false)
    const selectedBacklogItem = ref(null)
    const showPOModal = ref(false)
    const selectedBacklogForPO = ref(null)
    const poModalMode = ref('create')

    // Use shared filters
    const {
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      getCurrentFilters
    } = useFilters()

    const ordersData = ref({ fulfilled: 187, goal: 200 })
    const fillRate = ref(96.8)

    const revenueGoal = computed(() => {
      // $800K per month, so if looking at all months (12 months), goal is 12 * 800K = 9.6M
      const monthlyGoal = 800000
      if (selectedPeriod.value === 'all') {
        return monthlyGoal * 12 // $9,600,000 for the full year
      }
      return monthlyGoal // $800,000 for a single month
    })

    const revenueGoalDisplay = computed(() => {
      if (revenueGoal.value >= 1000000) {
        return `$${(revenueGoal.value / 1000000).toFixed(1)}M`
      }
      return `$${(revenueGoal.value / 1000).toFixed(0)}K`
    })

    const statusData = computed(() => {
      const counts = { delivered: 0, shipped: 0, processing: 0, backordered: 0 }
      allOrders.value.forEach(order => {
        const status = order.status.toLowerCase()
        if (counts[status] !== undefined) counts[status]++
      })
      return counts
    })

    const orderHealthMetrics = computed(() => {
      const totalOrders = allOrders.value.length
      const totalValue = allOrders.value.reduce((sum, order) => sum + (order.total_value || 0), 0)
      const avgOrderValue = totalOrders > 0 ? totalValue / totalOrders : 0

      // Calculate on-time delivery rate (delivered orders that arrived on or before expected date)
      const deliveredOrders = allOrders.value.filter(o => o.status.toLowerCase() === 'delivered')
      const onTimeDeliveries = deliveredOrders.filter(o => {
        if (o.actual_delivery && o.expected_delivery) {
          return new Date(o.actual_delivery) <= new Date(o.expected_delivery)
        }
        return false
      }).length
      const onTimeRate = deliveredOrders.length > 0 ? (onTimeDeliveries / deliveredOrders.length) * 100 : 0

      // Calculate average fulfillment speed (days from order to delivery for delivered orders)
      let totalDays = 0
      let countWithDates = 0
      deliveredOrders.forEach(o => {
        if (o.order_date && o.actual_delivery) {
          const orderDate = new Date(o.order_date)
          const deliveryDate = new Date(o.actual_delivery)
          const days = Math.round((deliveryDate - orderDate) / (1000 * 60 * 60 * 24))
          totalDays += days
          countWithDates++
        }
      })
      const avgFulfillmentDays = countWithDates > 0 ? totalDays / countWithDates : 0

      return {
        totalOrders,
        totalValue,
        avgOrderValue,
        onTimeRate,
        avgFulfillmentDays
      }
    })

    const categoryData = computed(() => {
      // Group inventory by category and calculate values
      // Filter inventory items to only include those with orders in the selected period
      const categoryMap = {}

      // Use a single neutral slate/gray color for all categories
      const singleColor = '#64748b' // Neutral slate gray color

      // Get SKUs from orders in the filtered time period
      const orderedSkus = new Set()
      allOrders.value.forEach(order => {
        if (order.items) {
          order.items.forEach(item => {
            orderedSkus.add(item.sku)
          })
        }
      })

      // Only include inventory items that have orders in the selected period
      // If no period is selected (all), include all inventory items
      const itemsToInclude = selectedPeriod.value === 'all'
        ? inventoryItems.value
        : inventoryItems.value.filter(item => orderedSkus.has(item.sku))

      itemsToInclude.forEach(item => {
        const cat = item.category.toLowerCase()
        if (!categoryMap[cat]) {
          categoryMap[cat] = {
            name: item.category,
            value: 0,
            color: singleColor,
            category: cat,
            count: 0
          }
        }
        categoryMap[cat].value += item.quantity_on_hand * item.unit_cost
        categoryMap[cat].count += 1
      })

      return Object.values(categoryMap)
    })

    const maxCategoryValue = computed(() => {
      if (categoryData.value.length === 0) return 1
      return Math.max(...categoryData.value.map(c => c.value))
    })

    const orderTrendData = computed(() => {
      // Group orders by month from the actual data
      const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

      // Initialize all months with 0 orders
      const monthMap = {}
      monthNames.forEach(month => {
        monthMap[month] = { month, orders: 0 }
      })

      // Count orders for each month
      if (Array.isArray(allOrders.value)) {
        allOrders.value.forEach(order => {
          if (order && order.order_date) {
            const date = new Date(order.order_date)
            const monthIndex = date.getMonth()
            // Check if monthIndex is valid (0-11)
            if (!isNaN(monthIndex) && monthIndex >= 0 && monthIndex <= 11) {
              const monthName = monthNames[monthIndex]
              monthMap[monthName].orders++
            }
          }
        })
      }

      // Return all months in order
      return monthNames.map(month => monthMap[month])
    })

    const maxOrderCount = computed(() => {
      if (orderTrendData.value.length === 0) return 10
      const max = Math.max(...orderTrendData.value.map(d => d.orders))
      // Round up to nearest 10 for cleaner axis, minimum 10
      return Math.max(10, Math.ceil(max / 10) * 10)
    })

    const topProducts = computed(() => {
      // Calculate top products from filtered order data
      const productMap = {}

      // allOrders is already filtered by API based on: month, warehouse, category, status
      allOrders.value.forEach(order => {
        if (order.items) {
          order.items.forEach(item => {
            const sku = item.sku

            // Find matching inventory item to get full product details
            // Note: inventoryItems is also filtered by API based on: warehouse, category
            const invItem = inventoryItems.value.find(i => i.sku === sku)

            // Skip products that don't match current inventory filters
            // (e.g., if filtering by warehouse A, don't show products from warehouse B)
            if (!invItem && (selectedLocation.value !== 'all' || selectedCategory.value !== 'all')) {
              return // Skip this product as it doesn't match inventory filters
            }

            if (!productMap[sku]) {
              productMap[sku] = {
                name: item.name,
                sku: sku,
                category: invItem?.category || 'Unknown',
                warehouse: invItem?.warehouse || 'Unknown',
                unitsOrdered: 0,
                revenue: 0,
                stockLevel: invItem ? (invItem.quantity_on_hand > invItem.reorder_point ? 'In Stock' : 'Low Stock') : 'Unknown',
                firstOrderDate: order.order_date
              }
            } else {
              // Update to EARLIEST order date (to show January at top when selecting All Months)
              if (order.order_date && (!productMap[sku].firstOrderDate || order.order_date < productMap[sku].firstOrderDate)) {
                productMap[sku].firstOrderDate = order.order_date
              }
            }
            productMap[sku].unitsOrdered += item.quantity
            productMap[sku].revenue += item.quantity * item.unit_price
          })
        }
      })

      // Convert to array, sort by first order date (earliest first = January at top), then by revenue, and take top 12
      return Object.values(productMap)
        .sort((a, b) => {
          // Sort by first order date (earliest first)
          // This ensures products first ordered in January appear before those first ordered in December
          const dateA = new Date(a.firstOrderDate || '9999-12-31')
          const dateB = new Date(b.firstOrderDate || '9999-12-31')
          if (dateA.getTime() !== dateB.getTime()) {
            return dateA.getTime() - dateB.getTime() // Earlier dates come first
          }
          // If dates are equal, sort by revenue (highest first)
          return b.revenue - a.revenue
        })
        .slice(0, 12)
    })

    const allBacklogItems = ref([])

    // Filter backlog based on inventory filters
    const backlogItems = computed(() => {
      if (selectedLocation.value === 'all' && selectedCategory.value === 'all') {
        return allBacklogItems.value
      }

      // Get SKUs of items that match the filters
      const validSkus = new Set(inventoryItems.value.map(item => item.sku))
      return allBacklogItems.value.filter(b => validSkus.has(b.item_sku))
    })

    const loadData = async () => {
      try {
        loading.value = true
        const filters = getCurrentFilters()

        const [summaryData, ordersData, inventoryData, backlogData] = await Promise.all([
          api.getDashboardSummary(filters),
          api.getOrders(filters),
          api.getInventory(filters),
          api.getBacklog()
        ])

        summary.value = summaryData
        allOrders.value = ordersData
        inventoryItems.value = inventoryData
        allBacklogItems.value = backlogData
      } catch (err) {
        error.value = 'Failed to load dashboard data: ' + err.message
      } finally {
        loading.value = false
      }
    }

    const calculatePercentage = (value, goal) => {
      return ((value / goal) * 100).toFixed(2)
    }

    // Compute total orders once for efficiency
    const totalOrders = computed(() => {
      return statusData.value.delivered + statusData.value.shipped +
             statusData.value.processing + statusData.value.backordered
    })

    const getCircleSegment = (value) => {
      return totalOrders.value > 0 ? (value / totalOrders.value) * 440 : 0
    }

    const getStockBadge = (level) => {
      if (level === 'In Stock') return 'success'
      if (level === 'Low Stock') return 'warning'
      return 'danger'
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

    const translateStockLevel = (stockLevel) => {
      const stockMap = {
        'In Stock': t('status.inStock'),
        'Low Stock': t('status.lowStock')
      }
      return stockMap[stockLevel] || stockLevel
    }

    const translatePriority = (priority) => {
      const priorityMap = {
        'high': t('priority.high'),
        'medium': t('priority.medium'),
        'low': t('priority.low'),
        'High': t('priority.high'),
        'Medium': t('priority.medium'),
        'Low': t('priority.low')
      }
      return priorityMap[priority] || priority
    }

    const formatDate = (dateString) => {
      if (!dateString) return '-'
      const { currentLocale } = useI18n()
      const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
      const date = new Date(dateString)
      return date.toLocaleDateString(locale, { month: 'short', day: 'numeric', year: 'numeric' })
    }

    const showProductDetail = (product) => {
      selectedProduct.value = product
      showProductModal.value = true
    }

    const showBacklogDetail = (item) => {
      selectedBacklogItem.value = item
      showBacklogModal.value = true
    }

    const openPOModal = (item) => {
      selectedBacklogForPO.value = item
      poModalMode.value = 'create'
      showPOModal.value = true
    }

    const viewPO = (item) => {
      selectedBacklogForPO.value = item
      poModalMode.value = 'view'
      showPOModal.value = true
    }

    const handlePOCreated = (poData) => {
      // Update the backlog item with the new PO ID
      const item = allBacklogItems.value.find(b => b.id === poData.backlog_item_id)
      if (item) {
        item.purchase_order_id = poData.id
        item.purchase_order = poData
      }
      showPOModal.value = false
    }

    // Watch for filter changes and reload data
    watch([selectedPeriod, selectedLocation, selectedCategory, selectedStatus], () => {
      loadData()
    })

    onMounted(loadData)

    return {
      t,
      loading,
      error,
      summary,
      ordersData,
      fillRate,
      statusData,
      orderHealthMetrics,
      categoryData,
      maxCategoryValue,
      orderTrendData,
      maxOrderCount,
      topProducts,
      backlogItems,
      calculatePercentage,
      getCircleSegment,
      getStockBadge,
      translateCategory,
      translateStockLevel,
      translatePriority,
      formatDate,
      revenueGoal,
      revenueGoalDisplay,
      showProductModal,
      selectedProduct,
      showProductDetail,
      showBacklogModal,
      selectedBacklogItem,
      showBacklogDetail,
      selectedPeriod,
      selectedCurrency: currentCurrency,
      formatCurrency,
      Math,
      translateProductName,
      translateWarehouse,
      showPOModal,
      selectedBacklogForPO,
      poModalMode,
      openPOModal,
      viewPO,
      handlePOCreated
    }
  }
}
</script>

<style scoped>
/*
 * Overview page styles.
 * Relies on global classes from App.vue: .page-header, .stats-grid, .stat-card,
 * .stat-label, .stat-value, .card, .card-header, .card-title, .table-container,
 * .num, .badge (+ variants), .btn/.btn-sm/.btn-primary/.btn-secondary,
 * .loading, .error, .empty-state. Only page-specific layout lives here.
 */

/* Vertical rhythm between page sections: 24px */
.dashboard-body {
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

.dashboard-section {
  min-width: 0;
}

/* Spacing between cards comes from the flex/grid gaps; drop the global card margin so it isn't doubled */
.dashboard-body .card {
  margin-bottom: 0;
}

/* Product names stay readable instead of wrapping onto 3 lines */
.cell-name {
  min-width: 180px;
}

/* Section eyebrow (labels style from the type scale) */
.section-title {
  margin: 0 0 var(--space-3);
  font-size: 0.6875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-3);
}

/* ---------- KPI row ---------- */

/*
 * Five KPIs: one row of 5 on wide screens. At narrower widths we switch to
 * 3 / 2 columns and let the revenue card (widest value) span 2 columns;
 * `dense` packing back-fills the gap so no row is left with a hole.
 */
.kpi-grid {
  grid-template-columns: repeat(5, minmax(0, 1fr));
  grid-auto-flow: row dense;
  margin-bottom: 0; /* section gap handles spacing */
}

.kpi-card {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

/* Reserve two label lines so values line up even when some labels wrap */
.kpi-card .stat-label {
  min-height: 3em;
  align-items: flex-start;
  margin-bottom: 0;
}

.kpi-card .stat-label::before {
  margin-top: 0.3em; /* keep the status dot on the first text line */
}

.kpi-card .stat-value {
  font-size: clamp(1.125rem, 12.5cqi, 1.625rem);
  margin-top: var(--space-1);
}

.kpi-goal {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-1) var(--space-2);
  margin-top: var(--space-2);
  margin-bottom: var(--space-4);
  font-size: 0.8125rem;
  color: var(--text-3);
}

.kpi-goal-value {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-weight: 500;
  color: var(--text-2);
}

.kpi-delta {
  padding: 0 var(--space-2);
  border-radius: var(--radius-pill);
  background: var(--neutral-soft);
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.75rem;
  font-weight: 500;
  line-height: 20px;
  color: var(--neutral);
}

/* Progress pinned to the card bottom so bars align across cards of differing height */
.kpi-progress-bar {
  width: 100%;
  height: 6px;
  margin-top: auto;
  background: var(--neutral-soft);
  border-radius: var(--radius-pill);
  overflow: hidden;
}

.kpi-progress {
  height: 100%;
  max-width: 100%;
  background: var(--accent);
  border-radius: var(--radius-pill);
  transition: width 600ms var(--ease);
}

.kpi-progress.success {
  background: var(--success);
}

/* ---------- Overview grid (2/3 + 1/3) ---------- */

.overview-grid {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  gap: var(--space-6);
}

.chart-card {
  min-width: 0;
}

.chart-card.full-width {
  grid-column: 1 / -1;
}

.count-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 24px;
  height: 22px;
  margin-left: var(--space-2);
  padding: 0 var(--space-2);
  border-radius: var(--radius-pill);
  background: var(--neutral-soft);
  border: 1px solid var(--neutral-border);
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--neutral);
  vertical-align: middle;
}

/* ---------- Order health ---------- */

.order-health-container {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  gap: var(--space-8);
  align-items: center;
}

.order-health-chart {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-4);
}

.donut-svg-compact {
  width: 184px;
  height: 184px;
  display: block;
}

/* Track and segment colors from the chart palette (CSS overrides presentation attrs) */
.donut-track {
  stroke: var(--chart-grid);
}

.donut-seg {
  transition: stroke-dasharray var(--dur) var(--ease), stroke-dashoffset var(--dur) var(--ease);
}

.donut-seg.seg-delivered { stroke: var(--chart-2); }
.donut-seg.seg-shipped { stroke: var(--chart-1); }
.donut-seg.seg-processing { stroke: var(--chart-3); }
.donut-seg.seg-backordered { stroke: var(--chart-5); }

.donut-center-label {
  font-family: var(--font-sans);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  fill: var(--text-3);
}

.donut-center-value {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 32px;
  font-weight: 600;
  letter-spacing: -0.02em;
  fill: var(--text);
}

.donut-legend-compact {
  display: grid;
  grid-template-columns: repeat(2, auto);
  gap: var(--space-2) var(--space-5);
}

.legend-item-compact {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: 0.8125rem;
  font-weight: 500;
  color: var(--text-2);
  white-space: nowrap;
}

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: var(--radius-pill);
  flex-shrink: 0;
}

.legend-dot.seg-delivered { background: var(--chart-2); }
.legend-dot.seg-shipped { background: var(--chart-1); }
.legend-dot.seg-processing { background: var(--chart-3); }
.legend-dot.seg-backordered { background: var(--chart-5); }

.order-health-metrics {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--space-3);
}

.health-metric {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-4);
  background: var(--surface-muted);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  min-width: 0;
}

.health-metric-label {
  font-size: 0.6875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-3);
}

.health-metric-value {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 1.375rem;
  font-weight: 600;
  letter-spacing: -0.02em;
  color: var(--text);
  overflow-wrap: anywhere;
}

.metric-good { color: var(--success); }
.metric-warning { color: var(--warning); }
.metric-bad { color: var(--danger); }

/* ---------- Inventory value by category ---------- */

.category-card {
  display: flex;
  flex-direction: column;
}

.horizontal-bar-chart {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: var(--space-5);
}

.h-bar-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.h-bar-meta {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: var(--space-3);
}

.h-bar-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-2);
  min-width: 0;
}

.h-bar-value {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.8125rem;
  font-weight: 500;
  color: var(--text);
  white-space: nowrap;
}

.h-bar-container {
  height: 8px;
  background: var(--chart-grid);
  border-radius: 4px;
  overflow: hidden;
}

.h-bar {
  height: 100%;
  background: var(--chart-1);
  border-radius: 4px;
  transition: width 600ms var(--ease);
}

/* ---------- Tables ---------- */

.is-clickable,
.clickable-row {
  cursor: pointer;
}

.cell-mono {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.8125rem;
  white-space: nowrap;
}

.cell-strong {
  color: var(--text);
  font-weight: 600;
}

.cell-date {
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.badge-num {
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.delay {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.8125rem;
  font-weight: 600;
  white-space: nowrap;
}

.delay-critical { color: var(--danger); }
.delay-warning { color: var(--warning); }

.col-actions {
  text-align: right;
  white-space: nowrap;
}

/* ---------- Empty state (no shortages) ---------- */

.no-backlog {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-3);
}

.success-icon-wrap {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
  border-radius: var(--radius-pill);
  background: var(--success-soft);
  border: 1px solid var(--success-border);
}

.success-icon {
  width: 24px;
  height: 24px;
  color: var(--success);
}

.no-backlog-text {
  margin: 0;
  font-size: 0.9375rem;
  font-weight: 600;
  color: var(--text-2);
}

/* ---------- Responsive ---------- */

/* 5 KPIs no longer fit comfortably: 3 columns, revenue spans 2 */
@media (max-width: 1360px) {
  .kpi-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .kpi-card-wide {
    grid-column: span 2;
  }

  .kpi-card .stat-value {
    font-size: 1.75rem;
  }
}

/* Chart + side list stack */
@media (max-width: 1200px) {
  .overview-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 900px) {
  .order-health-container {
    gap: var(--space-6);
  }
}

@media (max-width: 640px) {
  .kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .kpi-card .stat-value {
    font-size: 1.5rem;
  }

  .order-health-container {
    grid-template-columns: minmax(0, 1fr);
  }

  .order-health-metrics {
    gap: var(--space-2);
  }

  .health-metric {
    padding: var(--space-3);
  }

  .health-metric-value {
    font-size: 1.125rem;
  }
}

@media (max-width: 400px) {
  .kpi-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .kpi-card-wide {
    grid-column: auto;
  }
}

@media (prefers-reduced-motion: reduce) {
  .kpi-progress,
  .h-bar,
  .donut-seg {
    transition: none;
  }
}
</style>
