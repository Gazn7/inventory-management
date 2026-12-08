<template>
  <div class="reports">
    <div class="page-header">
      <h2>Performance Reports</h2>
      <p>View quarterly performance metrics and monthly trends</p>
    </div>

    <div v-if="loading" class="loading">Loading reports...</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <!-- Summary Stats: KPI row leads the page (global .stats-grid / .stat-card) -->
      <div class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">Total Revenue (YTD)</div>
          <div class="stat-value">${{ formatNumber(totalRevenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Avg Monthly Revenue</div>
          <div class="stat-value">${{ formatNumber(avgMonthlyRevenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Total Orders (YTD)</div>
          <div class="stat-value">{{ totalOrders }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">Best Performing Quarter</div>
          <div class="stat-value">{{ bestQuarter }}</div>
        </div>
      </div>

      <div class="reports-grid">
        <!-- Monthly Trends Chart (full width) -->
        <div class="card chart-card">
          <div class="card-header">
            <h3 class="card-title">Monthly Revenue Trend</h3>
          </div>
          <div class="chart-container">
            <div class="bar-chart">
              <div v-for="month in monthlyData" :key="month.month" class="bar-wrapper">
                <div class="bar-container">
                  <div
                    class="bar has-tip"
                    role="img"
                    :style="{ height: getBarHeight(month.revenue) + 'px' }"
                    :data-tip="'$' + formatNumber(month.revenue)"
                    :aria-label="'$' + formatNumber(month.revenue)"
                  ></div>
                </div>
                <div class="bar-label">{{ formatMonth(month.month) }}</div>
              </div>
            </div>
          </div>
        </div>

        <!-- Quarterly Performance -->
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">Quarterly Performance</h3>
          </div>
          <div class="table-container">
            <table class="reports-table">
              <thead>
                <tr>
                  <th>Quarter</th>
                  <th class="num">Total Orders</th>
                  <th class="num">Total Revenue</th>
                  <th class="num">Avg Order Value</th>
                  <th class="num">Fulfillment Rate</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="q in quarterlyData" :key="q.quarter">
                  <td class="row-label">{{ q.quarter }}</td>
                  <td class="num">{{ q.total_orders }}</td>
                  <td class="num">${{ formatNumber(q.total_revenue) }}</td>
                  <td class="num">${{ formatNumber(q.avg_order_value) }}</td>
                  <td class="num">
                    <span class="rate-badge" :class="getFulfillmentClass(q.fulfillment_rate)">
                      {{ q.fulfillment_rate }}%
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- Month-over-Month Comparison -->
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">Month-over-Month Analysis</h3>
          </div>
          <div class="table-container">
            <table class="reports-table">
              <thead>
                <tr>
                  <th>Month</th>
                  <th class="num">Orders</th>
                  <th class="num">Revenue</th>
                  <th class="num">Change</th>
                  <th class="num">Growth Rate</th>
                </tr>
              </thead>
              <tbody>
                <!-- index is still needed to compare with the previous month; the key uses month.month -->
                <tr v-for="(month, index) in monthlyData" :key="month.month">
                  <td class="row-label">{{ formatMonth(month.month) }}</td>
                  <td class="num">{{ month.order_count }}</td>
                  <td class="num">${{ formatNumber(month.revenue) }}</td>
                  <td class="num">
                    <span v-if="index > 0" :class="getChangeClass(month.revenue, monthlyData[index - 1].revenue)">
                      {{ getChangeValue(month.revenue, monthlyData[index - 1].revenue) }}
                    </span>
                    <span v-else class="muted">-</span>
                  </td>
                  <td class="num">
                    <span v-if="index > 0" :class="getChangeClass(month.revenue, monthlyData[index - 1].revenue)">
                      {{ getGrowthRate(month.revenue, monthlyData[index - 1].revenue) }}
                    </span>
                    <span v-else class="muted">-</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'Reports',
  data() {
    return {
      loading: true,
      error: null,
      quarterlyData: [],
      monthlyData: [],
      totalRevenue: 0,
      avgMonthlyRevenue: 0,
      totalOrders: 0,
      bestQuarter: ''
    }
  },
  mounted() {
    console.log('Reports component mounted')
    this.loadData()
  },
  methods: {
    async loadData() {
      console.log('Loading reports data...')
      try {
        this.loading = true

        // Fetch quarterly data
        console.log('Fetching quarterly data...')
        const quarterlyResponse = await axios.get('http://localhost:8001/api/reports/quarterly')
        this.quarterlyData = quarterlyResponse.data
        console.log('Quarterly data:', this.quarterlyData)

        // Fetch monthly data
        console.log('Fetching monthly data...')
        const monthlyResponse = await axios.get('http://localhost:8001/api/reports/monthly-trends')
        this.monthlyData = monthlyResponse.data
        console.log('Monthly data:', this.monthlyData)

        // Calculate summary stats
        console.log('Calculating summary stats...')
        this.calculateSummaryStats()
        console.log('Summary stats calculated')

      } catch (err) {
        console.log('Error loading reports:', err)
        this.error = 'Failed to load reports: ' + err.message
      } finally {
        this.loading = false
        console.log('Loading complete')
      }
    },

    calculateSummaryStats() {
      // Calculate total revenue
      var total = 0
      for (var i = 0; i < this.monthlyData.length; i++) {
        total = total + this.monthlyData[i].revenue
      }
      this.totalRevenue = total

      // Calculate average monthly revenue
      if (this.monthlyData.length > 0) {
        this.avgMonthlyRevenue = total / this.monthlyData.length
      } else {
        this.avgMonthlyRevenue = 0
      }

      // Calculate total orders
      var orders = 0
      for (var i = 0; i < this.monthlyData.length; i++) {
        orders = orders + this.monthlyData[i].order_count
      }
      this.totalOrders = orders

      // Find best quarter
      var bestQ = ''
      var bestRevenue = 0
      for (var i = 0; i < this.quarterlyData.length; i++) {
        if (this.quarterlyData[i].total_revenue > bestRevenue) {
          bestRevenue = this.quarterlyData[i].total_revenue
          bestQ = this.quarterlyData[i].quarter
        }
      }
      this.bestQuarter = bestQ
    },

    formatNumber(num) {
      console.log('Formatting number:', num)
      // Format number with commas
      var str = num.toString()
      var parts = str.split('.')
      var intPart = parts[0]
      var decPart = parts.length > 1 ? parts[1] : '00'

      var formatted = ''
      var count = 0
      for (var i = intPart.length - 1; i >= 0; i--) {
        if (count > 0 && count % 3 === 0) {
          formatted = ',' + formatted
        }
        formatted = intPart[i] + formatted
        count++
      }

      if (decPart.length === 1) {
        decPart = decPart + '0'
      }
      if (decPart.length > 2) {
        decPart = decPart.substring(0, 2)
      }

      return formatted + '.' + decPart
    },

    formatMonth(monthStr) {
      console.log('Formatting month:', monthStr)
      // Convert YYYY-MM to readable format
      var parts = monthStr.split('-')
      var year = parts[0]
      var month = parts[1]

      var monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
      var monthIndex = parseInt(month) - 1

      return monthNames[monthIndex] + ' ' + year
    },

    getBarHeight(revenue) {
      console.log('Calculating bar height for revenue:', revenue)
      // Calculate bar height (max height 200px)
      var maxRevenue = 0
      for (var i = 0; i < this.monthlyData.length; i++) {
        if (this.monthlyData[i].revenue > maxRevenue) {
          maxRevenue = this.monthlyData[i].revenue
        }
      }

      if (maxRevenue === 0) {
        return 0
      }

      var height = (revenue / maxRevenue) * 200
      return height
    },

    getFulfillmentClass(rate) {
      if (rate >= 90) {
        return 'badge success'
      } else if (rate >= 75) {
        return 'badge warning'
      } else {
        return 'badge danger'
      }
    },

    getChangeValue(current, previous) {
      var change = current - previous
      if (change > 0) {
        return '+$' + this.formatNumber(change)
      } else if (change < 0) {
        return '-$' + this.formatNumber(Math.abs(change))
      } else {
        return '$0.00'
      }
    },

    getChangeClass(current, previous) {
      var change = current - previous
      if (change > 0) {
        return 'positive-change'
      } else if (change < 0) {
        return 'negative-change'
      } else {
        return ''
      }
    },

    getGrowthRate(current, previous) {
      if (previous === 0) {
        return 'N/A'
      }

      var rate = ((current - previous) / previous) * 100
      var sign = rate > 0 ? '+' : ''

      return sign + rate.toFixed(1) + '%'
    }
  }
}
</script>

<style scoped>
/* Card, stat-card, table, badge, loading and error looks come from the global
   classes in App.vue. Only page-specific layout and chart styling lives here. */

/* ---------- Page layout ---------- */
/* Tables stack full width: each has 5-6 numeric columns and gets clipped side by side */
.reports-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--space-6);
  align-items: start;
}

.chart-card {
  grid-column: 1 / -1;
}

/* Grid gap owns the spacing; drop the global .card bottom margin inside the grid */
.reports-grid .card {
  margin-bottom: 0;
}

/* ---------- Tables ---------- */
.row-label {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-weight: 600;
  color: var(--text);
  white-space: nowrap;
}

.reports-table td.num {
  white-space: nowrap;
}

.rate-badge {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

.positive-change {
  color: var(--success);
  font-weight: 600;
}

.negative-change {
  color: var(--danger);
  font-weight: 600;
}

.muted {
  color: var(--text-4);
}

/* ---------- Monthly revenue chart ---------- */
.chart-container {
  padding-top: var(--space-2);
}

.bar-chart {
  display: flex;
  align-items: flex-end;
}

.bar-wrapper {
  flex: 1 1 0;
  min-width: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* Fixed 200px plot box (matches the 200px max in getBarHeight). Its background
   draws four equal gridline intervals; the bottom border is the baseline.
   Wrappers touch edge to edge so the lines read as continuous. */
.bar-container {
  position: relative;
  width: 100%;
  height: 200px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  padding: 0 var(--space-1);
  background-image: linear-gradient(to bottom, var(--chart-grid) 1px, transparent 1px);
  background-size: 100% 25%;
  border-bottom: 1px solid var(--border-strong);
}

.bar {
  width: 100%;
  max-width: 36px;
  background: var(--chart-1);
  border-radius: 4px 4px 0 0;
  cursor: pointer;
  transition: background-color var(--dur-fast) var(--ease);
}

.bar:hover {
  background: var(--accent-hover);
}

.bar-label {
  margin-top: var(--space-3);
  font-size: 11px;
  font-weight: 500;
  color: var(--chart-axis);
  text-align: center;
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

/* ---------- Responsive ---------- */
@media (max-width: 1200px) {
  .reports-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 900px) {
  .bar-label {
    font-size: 10px;
  }
}

/* Small screens: let the chart scroll horizontally instead of squeezing the
   month labels; top padding keeps the tooltip inside the scroll box. */
@media (max-width: 640px) {
  .chart-container {
    overflow-x: auto;
    padding-top: var(--space-6);
  }

  .bar-chart {
    min-width: 600px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .bar,
  .has-tip::after {
    transition: none;
  }
}
</style>
