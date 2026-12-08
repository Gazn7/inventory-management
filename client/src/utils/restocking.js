// Restocking recommendation logic.
//
// Pure functions (no Vue, no API calls) so the Restocking view can recompute
// instantly on every slider move. The server re-prices and re-checks the
// budget when an order is placed, so this is advisory, not authoritative.

// Lower rank = restocked first. Rising demand is the most urgent to cover.
const TREND_RANK = { increasing: 0, stable: 1, decreasing: 2 }

// Demand the current run-rate does not cover yet. Never negative: a falling
// forecast means there is nothing to restock, not a negative order. Floored
// because units are whole: the API rejects fractional quantities.
export function demandGap(forecast) {
  return Math.max(0, Math.floor(forecast.forecasted_demand - forecast.current_demand))
}

// Cost of covering every gap in full. Used as the top of the budget slider.
export function fullRestockCost(forecasts) {
  return forecasts.reduce((sum, f) => sum + demandGap(f) * f.unit_cost, 0)
}

// Priority order: trend first, then relative growth (gap / current demand),
// so a 50% jump on a small item beats a 1% drift on a large one. Ties fall
// back to SKU so the list never reshuffles between identical renders.
function compareByPriority(a, b) {
  const rankDiff = (TREND_RANK[a.trend] ?? 3) - (TREND_RANK[b.trend] ?? 3)
  if (rankDiff !== 0) return rankDiff
  const growthA = demandGap(a) / Math.max(1, a.current_demand)
  const growthB = demandGap(b) / Math.max(1, b.current_demand)
  if (growthB !== growthA) return growthB - growthA
  return a.item_sku.localeCompare(b.item_sku)
}

// Greedy fill: walk items in priority order and give each as many units as
// the remaining budget buys, capped at its gap. The last affordable item may
// be partially filled, and leftover money keeps flowing to later (often
// cheaper) items, so the budget is used as fully as whole units allow.
export function recommendRestock(forecasts, budget) {
  // Work in integer cents: repeated float subtraction of prices like 18.99
  // drifts and can make an affordable unit look unaffordable.
  let remainingCents = Math.max(0, Math.round(budget * 100))
  const lines = []

  // Filter on the cent-rounded price: a cost under half a cent would round to
  // 0 cents and make floor(remaining / 0) infinite.
  const candidates = forecasts.filter(f => demandGap(f) > 0 && Math.round(f.unit_cost * 100) > 0)
  candidates.sort(compareByPriority)

  for (const forecast of candidates) {
    const unitCents = Math.round(forecast.unit_cost * 100)
    const gap = demandGap(forecast)
    const quantity = Math.min(gap, Math.floor(remainingCents / unitCents))
    if (quantity <= 0) continue

    remainingCents -= quantity * unitCents
    lines.push({
      sku: forecast.item_sku,
      name: forecast.item_name,
      trend: forecast.trend,
      gap,
      quantity,
      unitCost: forecast.unit_cost,
      lineTotal: (quantity * unitCents) / 100,
      leadTimeDays: forecast.lead_time_days,
      partial: quantity < gap
    })
  }

  const totalCents = lines.reduce((sum, l) => sum + Math.round(l.lineTotal * 100), 0)
  return {
    lines,
    total: totalCents / 100,
    remaining: remainingCents / 100,
    // Same rule as the server: the order arrives with its slowest item.
    leadTimeDays: lines.length ? Math.max(...lines.map(l => l.leadTimeDays)) : 0
  }
}
