export default function StatCard({
  variant = 'blue',
  icon: Icon,
  label,
  value,
  delta,
  deltaType = 'up',
}) {
  return (
    <div className={`kpi-card kpi-${variant}`}>
      <div className="kpi-icon">
        {Icon && <Icon size={22} color="#ffffff" />}
      </div>
      <div>
        <div className="kpi-label">{label}</div>
        <div className="kpi-value">{value}</div>
        {delta && (
          <div className={`kpi-delta delta-${deltaType}`}>
            {delta}
          </div>
        )}
      </div>
    </div>
  )
}
