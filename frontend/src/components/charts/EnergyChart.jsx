import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Line,
} from 'recharts'

const TOOLTIP_STYLE = {
  backgroundColor: '#0a1530',
  border: '1px solid rgba(56, 189, 248, 0.35)',
  borderRadius: '10px',
  color: '#f8fafc',
  fontSize: '12px',
}

export default function EnergyChart({ data = [], showPredicted = false, height = 240 }) {
  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <AreaChart data={data} margin={{ top: 8, right: 12, left: -10, bottom: 0 }}>
          <defs>
            <linearGradient id="energyCyanGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#0ea5e9" stopOpacity={0.35} />
              <stop offset="95%" stopColor="#0ea5e9" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid stroke="rgba(148, 163, 184, 0.14)" strokeDasharray="3 3" />
          <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} tickLine={false} />
          <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
          <Tooltip contentStyle={TOOLTIP_STYLE} />
          <Area
            type="monotone"
            dataKey="actual"
            name="Actual (kWh)"
            stroke="#22d3ee"
            strokeWidth={2.5}
            fill="url(#energyCyanGrad)"
            dot={{ r: 3, fill: '#22d3ee' }}
          />
          {showPredicted && (
            <Line
              type="monotone"
              dataKey="predicted"
              name="Predicted (kWh)"
              stroke="#a855f7"
              strokeWidth={2}
              strokeDasharray="5 4"
              dot={{ r: 2.5, fill: '#a855f7' }}
            />
          )}
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}
