import { Link } from 'react-router-dom'
import { AlertTriangle } from 'lucide-react'

export default function AlertSummary({ alerts = [], showViewAll = true }) {
  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
      <div className="card-header" style={{ marginBottom: '4px' }}>
        <div className="card-title">
          <AlertTriangle size={16} color="#f59e0b" />
          <span>Recent Alerts</span>
        </div>
        {showViewAll && (
          <Link to="/anomalies" style={{ fontSize: '12px', color: '#38bdf8', textDecoration: 'none' }}>
            View All →
          </Link>
        )}
      </div>

      {alerts.map((a, idx) => {
        const sev = (a.severity || 'info').toLowerCase()
        const dotClass = sev === 'high' ? 'dot-high' : sev === 'medium' ? 'dot-medium' : 'dot-info'
        return (
          <div className="alert-row" key={idx}>
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
              <span className={dotClass} style={{ marginTop: '5px', flexShrink: 0 }} />
              <div>
                <div style={{ fontSize: '12.5px', fontWeight: 600, color: '#f8fafc' }}>
                  {a.title || a.anomaly_type || 'Alert'}
                </div>
                <div style={{ fontSize: '11.5px', color: '#94a3b8', marginTop: '2px' }}>
                  {a.description || a.explanation}
                </div>
              </div>
            </div>
            <span style={{ fontSize: '11px', color: '#64748b', whiteSpace: 'nowrap' }}>
              {a.time || ''}
            </span>
          </div>
        )
      })}
    </div>
  )
}
