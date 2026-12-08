import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  BarChart,
  Bar,
  Cell,
} from 'recharts'

const TOOLTIP_STYLE = {
  backgroundColor: '#0a1530',
  border: '1px solid rgba(56, 189, 248, 0.35)',
  borderRadius: '10px',
  color: '#f8fafc',
  fontSize: '12px',
}

export function SavingsTrendChart({ data = [], height = 210 }) {
  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 8, right: 14, left: -10, bottom: 0 }}>
          <CartesianGrid stroke="rgba(148, 163, 184, 0.14)" strokeDasharray="3 3" />
          <XAxis dataKey="label" stroke="#94a3b8" fontSize={11} tickLine={false} />
          <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
          <Tooltip contentStyle={TOOLTIP_STYLE} />
          <Line type="monotone" dataKey="before" name="Before (₹)" stroke="#38bdf8" strokeWidth={2.5} dot={{ r: 3.5 }} />
          <Line type="monotone" dataKey="after" name="After (₹)" stroke="#10b981" strokeWidth={2.5} dot={{ r: 3.5 }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

export function CostComparisonBarChart({ beforeCost, afterCost, height = 175 }) {
  const data = [
    { name: 'Current', cost: beforeCost, fill: '#0ea5e9' },
    { name: 'Optimised', cost: afterCost, fill: '#10b981' },
  ]
  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <BarChart data={data} margin={{ top: 10, right: 10, left: -12, bottom: 0 }}>
          <CartesianGrid stroke="rgba(148, 163, 184, 0.12)" strokeDasharray="3 3" />
          <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} tickLine={false} />
          <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
          <Tooltip contentStyle={TOOLTIP_STYLE} />
          <Bar dataKey="cost" name="Cost (₹)" radius={[8, 8, 0, 0]} barSize={46}>
            {data.map((entry, index) => (
              <Cell key={index} fill={entry.fill} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
