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
  border: '1px solid rgba(56, 189, 248, 0.35)',
  borderRadius: '10px',
  color: '#f8fafc',
  fontSize: '12px',
}

export default function ForecastChart({ data = [], height = 270 }) {
  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 8, right: 14, left: -10, bottom: 0 }}>
          <CartesianGrid stroke="rgba(148, 163, 184, 0.14)" strokeDasharray="3 3" />
          <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} tickLine={false} />
          <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
          <Tooltip contentStyle={TOOLTIP_STYLE} />
          <Line
            type="monotone"
            dataKey="actual"
            name="Actual (kWh)"
            stroke="#22d3ee"
            strokeWidth={2.5}
            dot={{ r: 3.5, fill: '#22d3ee' }}
            connectNulls
          />
          <Line
            type="monotone"
            dataKey="predicted"
            name="Predicted (kWh)"
            stroke="#a855f7"
            strokeWidth={2.5}
            strokeDasharray="5 4"
            dot={{ r: 3.5, fill: '#a855f7' }}
            connectNulls
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
