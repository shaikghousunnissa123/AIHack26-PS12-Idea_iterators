import { useEffect, useState } from 'react'
import { IndianRupee, Zap, Leaf, Download } from 'lucide-react'
import Topbar from '../components/common/Topbar'
import StatCard from '../components/dashboard/StatCard'
import { SavingsTrendChart } from '../components/charts/SavingsChart'
import EmissionChart from '../components/charts/EmissionChart'
import { DEMO_SAVINGS } from '../utils/demoData'
import { formatInr, formatKg, formatKwh } from '../utils/formatters'
import { getEmissions, getSavings } from '../services/optimisationService'
import { getExportReportUrl } from '../services/reportService'

export default function SavingsCO2() {
  const [data, setData] = useState(DEMO_SAVINGS)

  useEffect(() => {
    let active = true
    async function load() {
      try {
        const [savRes, emRes] = await Promise.all([getSavings(), getEmissions()])
        if (!active) return

        const baseCost = savRes.baseline_cost_inr ?? 0
        const optCost = savRes.optimised_cost_inr ?? 0
        const monthlySav = Math.round((savRes.estimated_savings_inr ?? 0) * 30)
        const dailyShifted = savRes.energy_shifted_kwh ?? 0
        const dailyWasteCo2 = emRes.potential_co2_reduction_from_waste_elimination_kg ?? 0

        setData({
          monthlySavings: monthlySav,
          energySaved: Math.round(dailyShifted * 30),
          co2Reduced: Math.round(dailyWasteCo2 * 30 * 10) / 10,
          costTrend: [
            { label: 'Week 1', before: Math.round(baseCost * 7), after: Math.round(optCost * 7) },
            { label: 'Week 2', before: Math.round(baseCost * 7), after: Math.round(optCost * 7) },
            { label: 'Week 3', before: Math.round(baseCost * 7), after: Math.round(optCost * 7) },
            { label: 'Week 4', before: Math.round(baseCost * 7), after: Math.round(optCost * 7) },
          ],
          beforeCo2: Math.round((emRes.baseline_co2_kg ?? 0) * 30),
          afterCo2: Math.round(Math.max(0, ((emRes.baseline_co2_kg ?? 0) - dailyWasteCo2) * 30)),
        })
      } catch {
        // Keep demo state if no dataset uploaded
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
        title="Savings & CO₂ Analysis"
        subtitle="Track your savings and environmental impact"
        rightContent={
          <a
            href={getExportReportUrl('csv')}
            className="btn btn-ghost"
            style={{ textDecoration: 'none' }}
          >
            <Download size={15} /> Export CSV
          </a>
        }
      />

      <div className="grid-3">
        <StatCard
          variant="green"
          icon={IndianRupee}
          label="Monthly Savings (Est.)"
          value={formatInr(data.monthlySavings)}
          delta="From tariff load shifting"
        />
        <StatCard
          variant="blue"
          icon={Zap}
          label="Energy Shifted / Month"
          value={formatKwh(data.energySaved)}
          delta="Peak to off-peak hours"
        />
        <StatCard
          variant="amber"
          icon={Leaf}
          label="Potential CO₂ Reduction"
          value={formatKg(data.co2Reduced)}
          delta="From avoidable spike waste"
        />
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="card-header">
            <div className="card-title">Cost Trend (Weekly)</div>
            <div style={{ display: 'flex', gap: '14px', fontSize: '12px' }}>
              <span style={{ color: '#38bdf8' }}>● Before</span>
              <span style={{ color: '#10b981' }}>● After</span>
            </div>
          </div>
          <SavingsTrendChart data={data.costTrend} height={220} />
        </div>

        <div className="card">
          <div className="card-header">
            <div className="card-title">CO₂ Reduction (Monthly Est.)</div>
            <span style={{ fontSize: '12px', color: '#34d399', fontWeight: 600 }}>Waste Elimination</span>
          </div>
          <EmissionChart beforeKg={data.beforeCo2} afterKg={data.afterCo2} height={220} />
        </div>
      </div>

      <div className="status-banner-green">
        <Leaf size={18} />
        <span>You are helping the environment! ~{data.co2Reduced} kg CO₂ avoidable waste identified per month.</span>
      </div>
    </>
  )
}
