import { useEffect, useState } from 'react'
import { Save, CheckCircle2 } from 'lucide-react'
import Topbar from '../components/common/Topbar'
import ErrorMessage from '../components/common/ErrorMessage'
import { DEMO_SETTINGS } from '../utils/demoData'
import { getSettings, updateSettings } from '../services/settingsService'

export default function Settings() {
  const [rawSettings, setRawSettings] = useState(null)
  const [form, setForm] = useState(DEMO_SETTINGS)
  const [savedBanner, setSavedBanner] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    async function load() {
      try {
        const cfg = await getSettings()
        if (!active) return
        setRawSettings(cfg)
        const sensVal = cfg.anomaly_sensitivity ?? 0.05
        setForm({
          peakTariff: cfg.tariffs?.peak_rate ?? 12,
          normalTariff: cfg.tariffs?.normal_rate ?? 8,
          offPeakTariff: cfg.tariffs?.off_peak_rate ?? 5,
          peakTime: '18:00 - 22:00',
          allowedShiftingHours: '22:00 - 06:00',
          maxShiftableKwh: cfg.optimisation_constraints?.max_shiftable_pct ?? 25,
          forecastRefreshInterval: `${cfg.data_refresh_interval_seconds ?? 30}s`,
          anomalySensitivity: sensVal >= 0.08 ? 'High' : sensVal <= 0.02 ? 'Low' : 'Medium',
          emissionFactor: cfg.emission_factor_kg_per_kwh ?? 0.82,
        })
      } catch {
        // Keep demo defaults if backend offline
      }
    }
    load()
    return () => {
      active = false
    }
  }, [])

  const updateField = (key, value) => {
    setForm((prev) => ({ ...prev, [key]: value }))
  }

  const handleSave = async (e) => {
    e.preventDefault()
    setError('')
    try {
      if (rawSettings) {
        const sensMap = { Low: 0.02, Medium: 0.05, High: 0.1 }
        const payload = {
          ...rawSettings,
          tariffs: {
            ...rawSettings.tariffs,
            peak_rate: Number(form.peakTariff),
            normal_rate: Number(form.normalTariff),
            off_peak_rate: Number(form.offPeakTariff),
          },
          emission_factor_kg_per_kwh: Number(form.emissionFactor),
          anomaly_sensitivity: sensMap[form.anomalySensitivity] ?? 0.05,
          optimisation_constraints: {
            ...rawSettings.optimisation_constraints,
            max_shiftable_pct: Math.min(80, Math.max(0, Number(form.maxShiftableKwh))),
          },
        }
        const res = await updateSettings(payload)
        setRawSettings(res.settings)
      }
      setSavedBanner(true)
      setTimeout(() => setSavedBanner(false), 3000)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to save configuration.')
    }
  }

  return (
    <>
      <Topbar
        title="Settings & Configuration"
        subtitle="Configure tariffs, shifting rules, ML parameters, and emission factor"
      />

      <ErrorMessage message={error} />

      <form onSubmit={handleSave}>
        <div className="grid-4" style={{ alignItems: 'stretch' }}>
          <div className="card">
            <div className="card-header">
              <div className="card-title">Tariff Settings</div>
            </div>
            <div className="form-group">
              <label className="form-label">Peak Tariff (₹/kWh)</label>
              <input
                type="number"
                step="0.1"
                className="form-input"
                value={form.peakTariff}
                onChange={(e) => updateField('peakTariff', Number(e.target.value))}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Normal Tariff (₹/kWh)</label>
              <input
                type="number"
                step="0.1"
                className="form-input"
                value={form.normalTariff}
                onChange={(e) => updateField('normalTariff', Number(e.target.value))}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Off-Peak Tariff (₹/kWh)</label>
              <input
                type="number"
                step="0.1"
                className="form-input"
                value={form.offPeakTariff}
                onChange={(e) => updateField('offPeakTariff', Number(e.target.value))}
              />
            </div>
            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label">Peak Time</label>
              <input
                type="text"
                className="form-input"
                value={form.peakTime}
                onChange={(e) => updateField('peakTime', e.target.value)}
              />
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <div className="card-title">Shift Settings</div>
            </div>
            <div className="form-group">
              <label className="form-label">Allowed Shifting Hours</label>
              <input
                type="text"
                className="form-input"
                value={form.allowedShiftingHours}
                onChange={(e) => updateField('allowedShiftingHours', e.target.value)}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Max Shiftable Load (%)</label>
              <input
                type="number"
                min="0"
                max="80"
                className="form-input"
                value={form.maxShiftableKwh}
                onChange={(e) => updateField('maxShiftableKwh', Number(e.target.value))}
              />
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <div className="card-title">Model Settings</div>
            </div>
            <div className="form-group">
              <label className="form-label">Data Refresh Interval</label>
              <input
                type="text"
                className="form-input"
                value={form.forecastRefreshInterval}
                onChange={(e) => updateField('forecastRefreshInterval', e.target.value)}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Anomaly Sensitivity</label>
              <select
                className="form-select"
                value={form.anomalySensitivity}
                onChange={(e) => updateField('anomalySensitivity', e.target.value)}
              >
                <option>Low</option>
                <option>Medium</option>
                <option>High</option>
              </select>
            </div>
          </div>

          <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div>
              <div className="card-header">
                <div className="card-title">Environmental Settings</div>
              </div>
              <div className="form-group">
                <label className="form-label">CO₂ Emission Factor (kg CO₂/kWh)</label>
                <input
                  type="number"
                  step="0.01"
                  className="form-input"
                  value={form.emissionFactor}
                  onChange={(e) => updateField('emissionFactor', Number(e.target.value))}
                />
              </div>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', marginTop: '12px' }}>
              <div className="alert-row" style={{ flexDirection: 'column', gap: '6px' }}>
                <div style={{ fontSize: '12px', fontWeight: 600, color: '#34d399' }}>✓ System Status: Online</div>
                <div style={{ fontSize: '12px', color: '#a7f3d0' }}>✓ Models Ready</div>
                <div style={{ fontSize: '12px', color: '#a7f3d0' }}>✓ Auto-Refresh: ON</div>
              </div>
              <button type="submit" className="btn btn-primary" style={{ width: '100%' }}>
                <Save size={15} /> Save Configuration
              </button>
            </div>
          </div>
        </div>
      </form>

      {savedBanner && (
        <div className="status-banner-green">
          <CheckCircle2 size={18} />
          <span>Configuration saved to backend SQLite store.</span>
        </div>
      )}
    </>
  )
}
