import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts'

const TOOLTIP_STYLE = {
  backgroundColor: '#0a1530',
  border: '1px solid rgba(248, 113, 113, 0.4)',
  borderRadius: '10px',
  color: '#f8fafc',
  fontSize: '12px',
}

function AnomalyDot(props) {
  const { cx, cy, payload } = props
  if (cx === undefined || cy === undefined) return null
  if (payload?.isAnomaly) {
    return (
      <g>
        <circle cx={cx} cy={cy} r={8} fill="rgba(239, 68, 68, 0.28)" />
        <circle cx={cx} cy={cy} r={4.5} fill="#ef4444" stroke="#ffffff" strokeWidth={1.5} />
      </g>
    )
  }
  return <circle cx={cx} cy={cy} r={3} fill="#38bdf8" />
}

export default function AnomalyChart({ data = [], height = 220 }) {
  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 10, right: 14, left: -10, bottom: 0 }}>
          <CartesianGrid stroke="rgba(148, 163, 184, 0.14)" strokeDasharray="3 3" />
          <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} tickLine={false} />
          <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
          <Tooltip contentStyle={TOOLTIP_STYLE} />
          <Line
            type="monotone"
            dataKey="actual"
            name="Consumption (kWh)"
            stroke="#38bdf8"
            strokeWidth={2.2}
            dot={<AnomalyDot />}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
