import { useEffect, useState } from 'react'
import { Zap, IndianRupee, Leaf, Cloud } from 'lucide-react'
import Topbar from '../components/common/Topbar'
import StatCard from '../components/dashboard/StatCard'
import EnergyChart from '../components/charts/EnergyChart'
import AlertSummary from '../components/dashboard/AlertSummary'
import CircularGauge from '../components/common/CircularGauge'
import { DEMO_OVERVIEW } from '../utils/demoData'
import { formatInr, formatKg, formatKwh, shortTimeLabel } from '../utils/formatters'
import { getReportSummary } from '../services/reportService'
import { getEnergySeries } from '../services/energyService'
import { predictForecast } from '../services/forecastService'
import { detectAnomalies } from '../services/anomalyService'

export default function Dashboard() {
  const [overview, setOverview] = useState(DEMO_OVERVIEW)
  const [perf, setPerf] = useState({
    accuracy: 95.2,
    precisionLabel: 'N/A',
    precisionPct: 90,
    monthlySavings: 12450,
    sourceLabel: 'Demo Preview',
  })

  useEffect(() => {
    let active = true
    async function load() {
      try {
        const [rep, seriesRes] = await Promise.all([
          getReportSummary(),
          getEnergySeries('hourly', 24),
        ])
        if (!active) return

        const energy = rep.energy_summary || {}
        const savings = rep.cost_savings_summary || {}
        const co2 = rep.co2_summary || {}

        let forecastMap = {}
        try {
          const fc = await predictForecast('hourly', 6)
          ;(fc.evaluation_series || []).forEach((pt) => {
            forecastMap[pt.timestamp] = pt.predicted_kwh
          })
        } catch {
          // Model may not be trained yet
        }

        const trendPoints = (seriesRes.points || []).slice(-12).map((p) => ({
          label: shortTimeLabel(p.timestamp),
          actual: p.usage_kwh,
          predicted: forecastMap[p.timestamp] ?? null,
        }))

        let alerts = DEMO_OVERVIEW.alerts
        try {
          const anomRes = await detectAnomalies(null, 'hourly')
          if (anomRes.anomalies?.length) {
            alerts = anomRes.anomalies.slice(0, 3).map((a) => ({
              severity: a.severity,
              title: a.severity.toUpperCase(),
              description: a.explanation,
              time: shortTimeLabel(a.timestamp),
            }))
          }
        } catch {
          // Ignore if no anomalies
        }

        const latestKwh = energy.latest_reading?.usage_kwh ?? DEMO_OVERVIEW.currentConsumption
        const dailyBaselineCost = savings.baseline_cost_inr ?? DEMO_OVERVIEW.todayCost
        const dailySavings = savings.estimated_savings_inr ?? DEMO_OVERVIEW.potentialSavings
        const baselineCo2 = co2.baseline_co2_kg ?? DEMO_OVERVIEW.co2Emissions

        setOverview({
          currentConsumption: latestKwh,
          todayCost: dailyBaselineCost,
          potentialSavings: dailySavings * 30,
          co2Emissions: baselineCo2,
          trend: trendPoints.length ? trendPoints : DEMO_OVERVIEW.trend,
          alerts,
        })

        const mape = rep.forecast_summary?.metrics?.mape
        const accuracy = mape !== null && mape !== undefined ? Math.max(0, Math.round((100 - mape) * 10) / 10) : 95.0
        const prec = rep.anomaly_summary?.evaluation?.precision

        setPerf({
          accuracy,
          precisionLabel: prec !== null && prec !== undefined ? `${(prec * 100).toFixed(1)}%` : 'Unlabelled',
          precisionPct: prec !== null && prec !== undefined ? prec * 100 : 88,
          monthlySavings: Math.round(dailySavings * 30),
          sourceLabel: `Live API (${energy.dataset || 'active'})`,
        })
      } catch {
        // Keep demo state when no dataset is uploaded or backend is offline
      }
    }
    load()
    return () => {
      active = false
    }
  }, [])

  return (
    <>
      <Topbar
        title="Industrial Energy Optimisation"
        subtitle="Monitor • Predict • Detect • Optimise"
      />

      <div className="grid-4">
        <StatCard
          variant="blue"
          icon={Zap}
          label="Current Consumption"
          value={formatKwh(overview.currentConsumption)}
          delta="Latest interval reading"
          deltaType="up"
        />
        <StatCard
          variant="purple"
          icon={IndianRupee}
          label="Daily Energy Cost"
          value={formatInr(overview.todayCost)}
          delta="Tariff-weighted baseline"
          deltaType="up"
        />
        <StatCard
          variant="green"
          icon={Leaf}
          label="Potential Savings"
          value={formatInr(overview.potentialSavings)}
          delta="Estimated / month"
          deltaType="up"
        />
        <StatCard
          variant="amber"
          icon={Cloud}
          label="CO₂ Emissions"
          value={formatKg(overview.co2Emissions)}
          delta="Daily baseline"
          deltaType="up"
        />
      </div>

      <div className="grid-2-asym">
        <div className="card">
          <div className="card-header">
            <div className="card-title">Energy Consumption Trend</div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '14px', fontSize: '12px' }}>
              <span style={{ color: '#22d3ee' }}>● Actual</span>
              <span style={{ color: '#a855f7' }}>● Predicted</span>
              <span className="pill-btn active" style={{ padding: '4px 10px' }}>Today</span>
            </div>
          </div>
          <EnergyChart data={overview.trend} showPredicted height={235} />
        </div>

        <AlertSummary alerts={overview.alerts} />
      </div>

      <div className="card">
        <div className="card-header">
          <div className="card-title">Model Performance</div>
          <span style={{ fontSize: '12px', color: '#94a3b8' }}>{perf.sourceLabel}</span>
        </div>
        <div className="grid-3">
          <CircularGauge valueText={`${perf.accuracy}%`} label="Accuracy (100 - MAPE)" percent={perf.accuracy} color="#3b82f6" />
          <CircularGauge valueText={perf.precisionLabel} label="Precision (Anomaly Detection)" percent={perf.precisionPct} color="#22d3ee" />
          <CircularGauge valueText={`₹${perf.monthlySavings.toLocaleString('en-IN')}`} label="Estimated Monthly Savings" percent={84} color="#10b981" />
        </div>
      </div>
    </>
  )
}
