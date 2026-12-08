import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Cell,
} from 'recharts'

const TOOLTIP_STYLE = {
  backgroundColor: '#0a1530',
  border: '1px solid rgba(16, 185, 129, 0.35)',
  borderRadius: '10px',
  color: '#f8fafc',
  fontSize: '12px',
}

export default function EmissionChart({ beforeKg, afterKg, height = 210 }) {
  const data = [
    { name: 'Before', kg: beforeKg, fill: '#0ea5e9' },
    { name: 'After', kg: afterKg, fill: '#10b981' },
  ]
  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <BarChart data={data} margin={{ top: 10, right: 14, left: -10, bottom: 0 }}>
          <CartesianGrid stroke="rgba(148, 163, 184, 0.14)" strokeDasharray="3 3" />
          <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} tickLine={false} />
          <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
          <Tooltip contentStyle={TOOLTIP_STYLE} />
          <Bar dataKey="kg" name="CO₂ (kg)" radius={[8, 8, 0, 0]} barSize={56}>
            {data.map((entry, i) => (
              <Cell key={i} fill={entry.fill} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
