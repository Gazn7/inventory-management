<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <div class="budget-top">
          <label for="budget-slider" class="budget-label">{{ t('restocking.budget') }}</label>
          <div class="budget-display">{{ formatUsd(budget) }}</div>
        </div>
        <div class="budget-controls">
          <input
            id="budget-slider"
            class="budget-slider"
            type="range"
            min="0"
            :max="maxBudget"
            step="100"
            :value="budget"
            :style="{ '--fill': sliderFill + '%' }"
            :aria-label="t('restocking.budget')"
            :aria-valuetext="formatUsd(budget)"
            @input="onBudgetInput($event.target.value)"
          />
          <input
            class="budget-number"
            type="number"
            min="0"
            :max="displayMax"
            :step="displayStep"
            :value="displayBudget"
            :aria-label="t('restocking.budget')"
            @change="onBudgetInput($event.target.value, $event.target)"
          />
        </div>
        <p class="budget-hint">{{ t('restocking.budgetHint') }}</p>
      </div>

      <div class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.budget') }}</div>
          <div class="stat-value">{{ formatUsd(budget) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.recommendedTotal') }}</div>
          <div class="stat-value">{{ formatUsd(recommendation.total, 2) }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.remaining') }}</div>
          <div class="stat-value">{{ formatUsd(recommendation.remaining, 2) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.leadTime') }}</div>
          <div class="stat-value">{{ leadTimeText }}</div>
        </div>
      </div>

      <div v-if="orderResult" class="banner banner-success" role="status">
        <span>{{ t('restocking.orderPlaced', { number: orderResult.order_number, days: orderResult.lead_time_days }) }}</span>
        <router-link to="/orders" class="banner-link">{{ t('restocking.viewOrders') }}</router-link>
      </div>
      <div v-if="orderError" class="banner banner-error" role="alert">{{ orderError }}</div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">
            {{ t('restocking.recommendations') }}
            ({{ t('restocking.itemsCount', { count: recommendation.lines.length }) }})
          </h3>
          <button
            type="button"
            class="btn-primary"
            :disabled="recommendation.lines.length === 0 || submitting || orderPlaced"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="recommendation.lines.length === 0" class="empty-note">
          {{ nothingToRestock ? t('restocking.nothingToRestock') : t('restocking.noRecommendations') }}
        </div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.itemName') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th class="num">{{ t('restocking.table.gap') }}</th>
                <th class="num">{{ t('restocking.table.quantity') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.lineTotal') }}</th>
                <th class="num">{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="line in recommendation.lines" :key="line.sku">
                <td><strong>{{ line.sku }}</strong></td>
                <td>{{ translateProductName(line.name) }}</td>
                <td>
                  <span :class="['badge', line.trend]">{{ t('trends.' + line.trend) }}</span>
                </td>
                <td class="num">{{ line.gap }}</td>
                <td class="num">
                  {{ line.quantity }}
                  <span v-if="line.partial" class="partial-tag">{{ t('restocking.partial') }}</span>
                </td>
                <td class="num">{{ formatUsd(line.unitCost, 2) }}</td>
                <td class="num"><strong>{{ formatUsd(line.lineTotal, 2) }}</strong></td>
                <td class="num">{{ t('restocking.leadTimeDays', { days: line.leadTimeDays }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals, convertAmount } from '../utils/currency'
import { demandGap, fullRestockCost, recommendRestock } from '../utils/restocking'

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, translateProductName } = useI18n()

    const loading = ref(true)
    const error = ref(null)
    const forecasts = ref([])

    // Budget is always held in USD; formatting converts for JPY display.
    const budget = ref(0)
    const submitting = ref(false)
    const orderResult = ref(null)
    const orderError = ref(null)
    // True after a successful order until the budget changes. The lines are
    // unchanged after submit, so without this a second click would place an
    // identical duplicate order.
    const orderPlaced = ref(false)

    // Slider top: full restock cost rounded UP to the next 1000 so the
    // maximum position always affords every gap. Floor of 1000 keeps the
    // slider usable if nothing needs restocking.
    const maxBudget = computed(() => {
      const cost = fullRestockCost(forecasts.value)
      return Math.max(1000, Math.ceil(cost / 1000) * 1000)
    })

    const sliderFill = computed(() => (budget.value / maxBudget.value) * 100)

    const recommendation = computed(() => recommendRestock(forecasts.value, budget.value))

    const nothingToRestock = computed(() => forecasts.value.every(f => demandGap(f) === 0))

    const leadTimeText = computed(() => {
      const lines = recommendation.value.lines
      if (!lines.length) return '-'
      return t('restocking.leadTimeDays', { days: recommendation.value.leadTimeDays })
    })

    const formatUsd = (amount, decimals = 0) => {
      return decimals
        ? formatCurrencyWithDecimals(amount, currentCurrency.value, decimals)
        : formatCurrency(amount, currentCurrency.value)
    }

    // The number box works in the displayed currency while `budget` stays USD
    // (single source of truth). The rate is derived from convertAmount so it
    // is never hardcoded here; typed amounts are divided by it to get USD.
    const rate = computed(() => convertAmount(1, currentCurrency.value))
    const displayBudget = computed(() => convertAmount(budget.value, currentCurrency.value))
    const displayMax = computed(() => convertAmount(maxBudget.value, currentCurrency.value))
    const displayStep = computed(() => 100 * rate.value)

    // Shared by slider and number box: ignore NaN, clamp to [0, max].
    // If the typed value was rejected/clamped, resync the number input DOM.
    const onBudgetInput = (raw, el) => {
      const n = Number(raw)
      if (raw === '' || Number.isNaN(n)) {
        if (el) el.value = displayBudget.value
        return
      }
      // Slider passes USD; the number box (el set) passes displayed currency.
      const usd = el ? n / rate.value : n
      budget.value = Math.min(maxBudget.value, Math.max(0, usd))
      if (el) el.value = displayBudget.value
    }

    // A banner describes the previous budget/selection, so drop it on change.
    watch(budget, () => {
      orderResult.value = null
      orderError.value = null
      orderPlaced.value = false
    })

    const loadForecasts = async () => {
      try {
        loading.value = true
        error.value = null
        forecasts.value = await api.getDemandForecasts()
        // Default to 50% of the range, set once after load (not on reload).
        budget.value = Math.round(maxBudget.value / 2 / 100) * 100
      } catch (err) {
        error.value = t('restocking.loadFailed')
        console.error('Restocking load error:', err)
      } finally {
        loading.value = false
      }
    }

    const placeOrder = async () => {
      // Guard against double-submit (button is also disabled while submitting).
      if (submitting.value || orderPlaced.value || recommendation.value.lines.length === 0) return
      submitting.value = true
      orderResult.value = null
      orderError.value = null
      try {
        const order = await api.createRestockingOrder({
          budget: budget.value,
          items: recommendation.value.lines.map(l => ({ sku: l.sku, quantity: l.quantity }))
        })
        orderResult.value = order
        orderPlaced.value = true
      } catch (err) {
        const detail = err?.response?.data?.detail
        const detailText = typeof detail === 'string' ? detail : ''
        orderError.value = detailText
          ? `${t('restocking.orderFailed')} ${detailText}`
          : t('restocking.orderFailed')
        console.error('Place order error:', err)
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadForecasts)

    return {
      t,
      loading,
      error,
      budget,
      maxBudget,
      sliderFill,
      recommendation,
      nothingToRestock,
      leadTimeText,
      submitting,
      orderResult,
      orderError,
      orderPlaced,
      displayBudget,
      displayMax,
      displayStep,
      formatUsd,
      onBudgetInput,
      placeOrder,
      translateProductName
    }
  }
}
</script>

<style scoped>
.budget-card {
  margin-bottom: 1.5rem;
}

.budget-top {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 1rem;
  margin-bottom: 1rem;
}

.budget-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.budget-display {
  font-size: 2rem;
  font-weight: 700;
  color: #0f172a;
}

.budget-controls {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.budget-number {
  width: 120px;
  padding: 0.5rem 0.75rem;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 0.938rem;
  color: #0f172a;
  background: white;
}

.budget-number:focus-visible,
.btn-primary:focus-visible,
.budget-slider:focus-visible {
  outline: 2px solid #3b82f6;
  outline-offset: 2px;
}

.budget-hint {
  margin: 0.75rem 0 0;
  font-size: 0.813rem;
  color: #64748b;
}

/* Slider: filled portion is drawn with a gradient driven by --fill */
.budget-slider {
  flex: 1;
  min-width: 0;
  height: 8px;
  appearance: none;
  -webkit-appearance: none;
  border-radius: 4px;
  cursor: pointer;
  background: linear-gradient(to right, #0f172a 0%, #0f172a var(--fill, 50%), #e2e8f0 var(--fill, 50%), #e2e8f0 100%);
}

.budget-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: white;
  border: 2px solid #0f172a;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.3);
}

.budget-slider::-moz-range-thumb {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: white;
  border: 2px solid #0f172a;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.3);
}

.budget-slider::-moz-range-track {
  background: transparent;
}

.btn-primary {
  padding: 0.5rem 1.25rem;
  background: #0f172a;
  color: white;
  border: 1px solid #0f172a;
  border-radius: 6px;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-primary:hover:not(:disabled) {
  background: #1e293b;
}

.btn-primary:disabled {
  background: #cbd5e1;
  border-color: #cbd5e1;
  color: #64748b;
  cursor: not-allowed;
}

.banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.75rem;
  padding: 0.875rem 1.25rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
  font-size: 0.938rem;
  font-weight: 500;
}

.banner-success {
  background: #d1fae5;
  color: #065f46;
  border: 1px solid #a7f3d0;
}

.banner-error {
  background: #fecaca;
  color: #991b1b;
  border: 1px solid #fca5a5;
}

.banner-link {
  color: inherit;
  font-weight: 600;
  text-decoration: underline;
}

th.num,
td.num {
  text-align: right;
}

.partial-tag {
  display: inline-block;
  margin-left: 0.375rem;
  padding: 0.125rem 0.375rem;
  border-radius: 4px;
  background: #fed7aa;
  color: #92400e;
  font-size: 0.688rem;
  font-weight: 600;
  text-transform: uppercase;
}

.empty-note {
  padding: 1.5rem;
  text-align: center;
  color: #64748b;
}

@media (max-width: 640px) {
  .budget-top,
  .budget-controls {
    flex-direction: column;
    align-items: stretch;
  }

  .budget-number {
    width: 100%;
  }

  .budget-display {
    font-size: 1.5rem;
  }
}
</style>
