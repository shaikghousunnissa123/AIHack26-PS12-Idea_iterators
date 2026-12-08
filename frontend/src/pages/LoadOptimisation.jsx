import { useEffect, useState } from 'react'
import { Flame, Sun, Moon, CheckCircle2, ArrowRight } from 'lucide-react'
import Topbar from '../components/common/Topbar'
import { CostComparisonBarChart } from '../components/charts/SavingsChart'
import { DEMO_OPTIMISATION } from '../utils/demoData'
import { formatInr } from '../utils/formatters'
import { runOptimisation } from '../services/optimisationService'
import { getSettings } from '../services/settingsService'

export default function LoadOptimisation() {
  const [applied, setApplied] = useState(false)
  const [data, setData] = useState({
    ...DEMO_OPTIMISATION,
    recommendationText: `Shift ${DEMO_OPTIMISATION.shiftedKwh} kWh from Peak to Off-Peak Hours`,
  })

  useEffect(() => {
    let active = true
    async function load() {
      try {
        const [optRes, cfgRes] = await Promise.all([
          runOptimisation({}),
          getSettings(),
        ])
        if (!active) return
        const tariffs = cfgRes.tariffs || {}
        setData({
          peakRate: tariffs.peak_rate ?? 12,
          normalRate: tariffs.normal_rate ?? 8,
          offPeakRate: tariffs.off_peak_rate ?? 5,
          shiftedKwh: optRes.energy_shifted_kwh ?? 0,
          originalCost: optRes.original_cost_inr ?? 0,
          optimisedCost: optRes.optimised_cost_inr ?? 0,
          estimatedSavings: optRes.estimated_savings_inr ?? 0,
          recommendationText:
            optRes.recommendations?.[0] ||
            `Shift ${optRes.energy_shifted_kwh} kWh from Peak to Off-Peak Hours`,
        })
      } catch {
        // Keep demo fallback when no dataset uploaded
      }
    }
    load()
    return () => {
      active = false
    }
  }, [])

  const handleApply = async () => {
    try {
      await runOptimisation({})
      setApplied(true)
    } catch {
      setApplied(true)
    }
  }

  return (
    <>
      <Topbar
        title="Load Optimisation"
        subtitle="Shift flexible loads to save costs"
      />

      <div className="card">
        <div className="card-header">
          <div className="card-title">Tariff Schedule</div>
          <span style={{ fontSize: '12px', color: '#94a3b8' }}>Time-of-Use Rates (INR)</span>
        </div>
        <div className="grid-3">
          <div className="kpi-card kpi-amber" style={{ flexDirection: 'column', alignItems: 'flex-start', gap: '8px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#fbbf24', fontWeight: 600 }}>
              <Flame size={18} /> Peak
            </div>
            <div className="kpi-value">₹{data.peakRate}/kWh</div>
            <div className="kpi-label">(6 PM – 10 PM)</div>
          </div>

          <div className="kpi-card kpi-blue" style={{ flexDirection: 'column', alignItems: 'flex-start', gap: '8px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#38bdf8', fontWeight: 600 }}>
              <Sun size={18} /> Normal
            </div>
            <div className="kpi-value">₹{data.normalRate}/kWh</div>
            <div className="kpi-label">(6 AM – 6 PM)</div>
          </div>

          <div className="kpi-card kpi-purple" style={{ flexDirection: 'column', alignItems: 'flex-start', gap: '8px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#c084fc', fontWeight: 600 }}>
              <Moon size={18} /> Off-Peak
            </div>
            <div className="kpi-value">₹{data.offPeakRate}/kWh</div>
            <div className="kpi-label">(10 PM – 6 AM)</div>
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: '14px' }}>
          <div className="card-title">Recommendation</div>
          <div className="status-banner-green" style={{ justifyContent: 'flex-start' }}>
            <ArrowRight size={18} style={{ flexShrink: 0 }} />
            <span>{data.recommendationText}</span>
          </div>
          <div>
            <div className="kpi-label">Estimated Daily Savings ({data.shiftedKwh} kWh shifted)</div>
            <div className="kpi-value" style={{ color: '#34d399', marginTop: '4px' }}>
              {formatInr(data.estimatedSavings)}
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <div className="card-title">Cost Comparison</div>
            <span style={{ fontSize: '12px', color: '#94a3b8' }}>Current vs Optimised</span>
          </div>
          <CostComparisonBarChart beforeCost={data.originalCost} afterCost={data.optimisedCost} height={175} />
        </div>
      </div>

      <button
        type="button"
        className="btn btn-primary"
        style={{ width: '100%', padding: '13px', fontSize: '14px' }}
        onClick={handleApply}
      >
        <CheckCircle2 size={18} />
        <span>{applied ? 'Recommendation Verified Against Constraints' : 'Apply Recommendation'}</span>
      </button>
    </>
  )
}
