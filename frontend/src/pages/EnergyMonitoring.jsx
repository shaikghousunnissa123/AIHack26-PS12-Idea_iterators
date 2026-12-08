import { useEffect, useState } from 'react'
import { Zap, IndianRupee, Activity, Lightbulb, Radio } from 'lucide-react'
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip } from 'recharts'
import Topbar from '../components/common/Topbar'
import StatCard from '../components/dashboard/StatCard'
import EnergyChart from '../components/charts/EnergyChart'
import { DEMO_MONITORING } from '../utils/demoData'
import { formatInr, formatKwh, shortTimeLabel } from '../utils/formatters'
import { generateSimulatedReading, getEnergySeries, getEnergySummary } from '../services/energyService'

export default function EnergyMonitoring() {
  const [granularity, setGranularity] = useState('hourly')
  const [range, setRange] = useState('Last 7 Days')
  const [summary, setSummary] = useState({
    totalUsage: DEMO_MONITORING.totalUsage,
    totalCost: DEMO_MONITORING.totalCost,
    peakUsage: DEMO_MONITORING.peakUsage,
    peakWindow: 'Peak Window: 6 PM - 10 PM',
    trend: 'stable',
  })
  const [chartData, setChartData] = useState(DEMO_MONITORING.hourly)
  const [simNote, setSimNote] = useState('')

  useEffect(() => {
    let active = true
    async function load() {
      try {
        const limit = range === 'Last 7 Days' ? 168 : range === 'Last 30 Days' ? 720 : 1500
        const [sumRes, serRes] = await Promise.all([
          getEnergySummary(),
          getEnergySeries(granularity, limit),
        ])
        if (!active) return

        const pts = (serRes.points || []).slice(-48).map((p) => ({
          label: granularity === 'hourly' ? shortTimeLabel(p.timestamp) : p.timestamp,
          actual: p.usage_kwh,
        }))
        if (pts.length) setChartData(pts)

        const topPeak = sumRes.peak_periods?.[0]
        setSummary({
          totalUsage: sumRes.total_kwh ?? DEMO_MONITORING.totalUsage,
          totalCost: Math.round((sumRes.total_kwh ?? 0) * 8),
          peakUsage: topPeak ? topPeak.usage_kwh : sumRes.max_kwh,
          peakWindow: topPeak ? `Peak at ${shortTimeLabel(topPeak.timestamp)}` : 'Peak Window',
          trend: serRes.trend || 'stable',
        })
      } catch {
        setChartData(DEMO_MONITORING[granularity] || DEMO_MONITORING.hourly)
      }
    }
    load()
    return () => {
      active = false
    }
  }, [granularity, range])

  const handleSimulate = async () => {
    try {
      const res = await generateSimulatedReading()
      setSimNote(`Simulated Reading: ${res.usage_kwh} kWh (${res.load_type}) — ${res.note}`)
    } catch {
      setSimNote('Simulated Reading (Demo): 48.5 kWh')
    }
  }

  return (
    <>
      <Topbar
        title="Energy Monitoring"
        subtitle="Track your factory's energy usage"
        rightContent={
          <div style={{ display: 'flex', gap: '10px' }}>
            <button type="button" className="btn btn-ghost" onClick={handleSimulate}>
              <Radio size={15} /> Simulate Reading
            </button>
            <select
              className="form-select"
              style={{ width: '145px' }}
              value={range}
              onChange={(e) => setRange(e.target.value)}
            >
              <option>Last 7 Days</option>
              <option>Last 30 Days</option>
              <option>All Available</option>
            </select>
          </div>
        }
      />

      {simNote && <div className="status-banner-green">{simNote}</div>}

      <div className="grid-3">
        <StatCard
          variant="blue"
          icon={Zap}
          label="Total Usage"
          value={formatKwh(summary.totalUsage)}
          delta={`Trend: ${summary.trend}`}
        />
        <StatCard
          variant="purple"
          icon={IndianRupee}
          label="Estimated Cost (Avg ₹8/kWh)"
          value={formatInr(summary.totalCost)}
          delta="From active dataset"
        />
        <StatCard
          variant="green"
          icon={Activity}
          label="Peak Usage"
          value={formatKwh(summary.peakUsage)}
          delta={summary.peakWindow}
        />
      </div>

      <div className="grid-2-asym">
        <div className="card">
          <div className="card-header">
            <div className="card-title">Consumption Overview</div>
            <div className="pill-group">
              {['hourly', 'daily', 'monthly'].map((g) => (
                <button
                  key={g}
                  type="button"
                  className={`pill-btn${granularity === g ? ' active' : ''}`}
                  onClick={() => setGranularity(g)}
                >
                  {g.charAt(0).toUpperCase() + g.slice(1)}
                </button>
              ))}
            </div>
          </div>
          <EnergyChart data={chartData} height={240} />
        </div>

        <div className="card">
          <div className="card-header">
            <div className="card-title">Machine Usage</div>
            <span style={{ fontSize: '11.5px', color: '#94a3b8' }}>Load Split (Est.)</span>
          </div>
          <div style={{ width: '100%', height: 175, position: 'relative' }}>
            <ResponsiveContainer>
              <PieChart>
                <Pie
                  data={DEMO_MONITORING.machines}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={48}
                  outerRadius={72}
                  paddingAngle={3}
                >
                  {DEMO_MONITORING.machines.map((m, idx) => (
                    <Cell key={idx} fill={m.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
            <div
              style={{
                position: 'absolute',
                inset: 0,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                pointerEvents: 'none',
                fontWeight: 700,
                fontSize: '16px',
              }}
            >
              45%
            </div>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', marginTop: '6px' }}>
            {DEMO_MONITORING.machines.map((m) => (
              <div key={m.name} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12.5px' }}>
                <span style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#cbd5e1' }}>
                  <span style={{ width: 9, height: 9, borderRadius: '50%', background: m.color }} />
                  {m.name}
                </span>
                <strong>{m.value}%</strong>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header" style={{ marginBottom: '10px' }}>
          <div className="card-title">
            <Lightbulb size={17} color="#f59e0b" />
            <span>Key Insights</span>
          </div>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '13px', color: '#cbd5e1' }}>
          <div>✓ Peak consumption observed at: {summary.peakWindow} ({formatKwh(summary.peakUsage)}).</div>
          <div>✓ Overall consumption trend is currently: <strong>{summary.trend}</strong>.</div>
        </div>
      </div>
    </>
  )
}
