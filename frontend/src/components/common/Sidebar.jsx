import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  Zap,
  TrendingUp,
  AlertTriangle,
  RefreshCw,
  Leaf,
  Database,
  Settings,
  Factory,
} from 'lucide-react'

const NAV_ITEMS = [
  { to: '/', label: 'Overview', icon: LayoutDashboard },
  { to: '/monitoring', label: 'Energy Monitoring', icon: Zap },
  { to: '/forecasting', label: 'AI Forecasting', icon: TrendingUp },
  { to: '/anomalies', label: 'Anomaly Detection', icon: AlertTriangle },
  { to: '/optimisation', label: 'Load Optimisation', icon: RefreshCw },
  { to: '/savings', label: 'Savings & CO₂', icon: Leaf },
  { to: '/data', label: 'Data Management', icon: Database },
  { to: '/settings', label: 'Settings & Configuration', icon: Settings },
]

export default function Sidebar({ isLive = true }) {
  return (
    <aside className="sidebar">
      <div className="brand-box">
        <div className="brand-top">
          <div className="brand-icon">
            <Factory size={20} />
          </div>
          <div>
            <div className="brand-title">ENERGY AI</div>
            <div className="brand-sub">Industrial Energy Intelligence</div>
          </div>
        </div>
        <div className="live-badge">
          <span className="live-dot" />
          <span>{isLive ? 'Live' : 'Demo'}</span>
        </div>
      </div>

      <nav className="nav-list">
        {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}
          >
            <Icon size={17} />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="greener-card">
        <div className="greener-icon">
          <Leaf size={18} />
        </div>
        <div className="greener-title">Greener Tomorrow</div>
        <div className="greener-sub">Save Energy • Reduce CO₂</div>
      </div>
    </aside>
  )
}
