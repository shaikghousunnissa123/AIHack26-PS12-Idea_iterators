export default function CircularGauge({ valueText, label, percent = 90, color = '#3b82f6' }) {
  const clamped = Math.max(0, Math.min(100, percent))
  const ringStyle = {
    background: `conic-gradient(${color} ${clamped * 3.6}deg, rgba(148, 163, 184, 0.16) 0deg)`,
  }
  return (
    <div className="gauge-wrap">
      <div className="gauge-ring" style={ringStyle}>
        <div className="gauge-inner">{valueText}</div>
      </div>
      <div style={{ fontSize: '12px', color: '#cbd5e1', textAlign: 'center', fontWeight: 500 }}>
        {label}
      </div>
    </div>
  )
}
