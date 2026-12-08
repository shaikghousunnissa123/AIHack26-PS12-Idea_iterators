import { useEffect, useState } from 'react'
import { AlertOctagon, AlertTriangle, Crosshair } from 'lucide-react'
import Topbar from '../components/common/Topbar'
import StatCard from '../components/dashboard/StatCard'
import AnomalyChart from '../components/charts/AnomalyChart'
import { DEMO_ANOMALIES } from '../utils/demoData'
import { shortTimeLabel } from '../utils/formatters'
import { detectAnomalies } from '../services/anomalyService'
import { getEnergySeries } from '../services/energyService'

export default function AnomalyDetection() {
  const [data, setData] = useState(DEMO_ANOMALIES)

  useEffect(() => {
    let active = true
    async function load() {
      try {
        const [anomRes, serRes] = await Promise.all([
          detectAnomalies(null, 'hourly'),
          getEnergySeries('hourly', 48),
        ])
        if (!active) return

        const anomSet = new Set((anomRes.anomalies || []).map((a) => a.timestamp))
        const chartSeries = (serRes.points || []).slice(-36).map((p) => ({
          label: shortTimeLabel(p.timestamp),
          actual: p.usage_kwh,
          isAnomaly: anomSet.has(p.timestamp),
        }))

        const list = anomRes.anomalies || []
        const highCount = list.filter((a) => a.severity === 'high').length
        const prec = anomRes.evaluation?.precision
        const first = list[0]

        setData({
          total: anomRes.anomaly_count ?? 0,
          highSeverity: highCount,
          precision: prec !== null && prec !== undefined ? `${(prec * 100).toFixed(1)}%` : 'Unlabelled',
          series: chartSeries.length ? chartSeries : DEMO_ANOMALIES.series,
          latestHighlight: first
            ? {
                title: first.anomaly_type.replaceAll('_', ' '),
                time: shortTimeLabel(first.timestamp),
                expected: first.expected_kwh,
                actual: first.actual_kwh,
                reason: first.explanation,
              }
            : DEMO_ANOMALIES.latestHighlight,
          history: list.slice(0, 8).map((a) => ({
            timestamp: a.timestamp.replace('T', ' ').slice(0, 16),
            type: a.anomaly_type.replaceAll('_', ' '),
            severity: a.severity.charAt(0).toUpperCase() + a.severity.slice(1),
            status: a.is_heuristic_idle ? 'Heuristic' : 'Detected',
            actual: a.actual_kwh,
            expected: a.expected_kwh,
          })),
        })
      } catch {
        // Keep demo state if no dataset uploaded yet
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
        title="Anomaly Detection"
        subtitle="Find unusual energy patterns"
      />

      <div className="grid-3">
        <StatCard
          variant="red"
          icon={AlertOctagon}
          label="Total Anomalies"
          value={data.total}
          delta="Detected via Isolation Forest"
          deltaType="neutral"
        />
        <StatCard
          variant="amber"
          icon={AlertTriangle}
          label="High Severity"
          value={data.highSeverity}
          delta="Requires immediate review"
          deltaType="down"
        />
        <StatCard
          variant="blue"
          icon={Crosshair}
          label="Precision"
          value={typeof data.precision === 'number' ? `${data.precision}%` : data.precision}
          delta="Feature-compared baseline"
          deltaType="up"
        />
      </div>

      <div className="card">
        <div className="card-header">
          <div className="card-title">Anomaly Alerts</div>
          <div style={{ display: 'flex', gap: '16px', fontSize: '12.5px' }}>
            <span style={{ color: '#38bdf8' }}>● Normal</span>
            <span style={{ color: '#ef4444' }}>● Anomaly</span>
          </div>
        </div>
        <AnomalyChart data={data.series} height={220} />
      </div>

      <div className="status-banner-red">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
          <strong style={{ display: 'flex', alignItems: 'center', gap: '8px', textTransform: 'capitalize' }}>
            <AlertTriangle size={17} />
            {data.latestHighlight.title}
          </strong>
          <span style={{ fontSize: '12px', opacity: 0.85 }}>{data.latestHighlight.time}</span>
        </div>
        <div style={{ fontSize: '13px' }}>
          Expected: <strong>{data.latestHighlight.expected} kWh</strong> &nbsp;|&nbsp;
          Actual: <strong>{data.latestHighlight.actual} kWh</strong>
        </div>
        <div style={{ fontSize: '12.5px', marginTop: '4px', opacity: 0.9 }}>
          Reason: {data.latestHighlight.reason}
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <div className="card-title">Recent Anomalies</div>
        </div>
        <table className="data-table">
          <thead>
            <tr>
              <th>Date & Time</th>
              <th>Type</th>
              <th>Severity</th>
              <th>Actual vs Expected</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {data.history.map((row, idx) => (
              <tr key={idx}>
                <td>{row.timestamp}</td>
                <td style={{ textTransform: 'capitalize' }}>{row.type}</td>
                <td>
                  <span className="severity-badge">
                    <span className={`dot-${row.severity.toLowerCase()}`} />
                    {row.severity}
                  </span>
                </td>
                <td>{row.actual} / {row.expected} kWh</td>
                <td>{row.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}
