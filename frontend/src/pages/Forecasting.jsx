import { useEffect, useState } from 'react'
import { Play, CheckCircle2 } from 'lucide-react'
import Topbar from '../components/common/Topbar'
import ForecastChart from '../components/charts/ForecastChart'
import ErrorMessage from '../components/common/ErrorMessage'
import { DEMO_FORECAST } from '../utils/demoData'
import { formatKwh, shortTimeLabel } from '../utils/formatters'
import { predictForecast, trainForecast } from '../services/forecastService'

export default function Forecasting() {
  const [horizonType, setHorizonType] = useState('hourly')
  const [series, setSeries] = useState(DEMO_FORECAST.series)
  const [nextHour, setNextHour] = useState(DEMO_FORECAST.nextHour)
  const [nextDay, setNextDay] = useState(DEMO_FORECAST.nextDay)
  const [mape, setMape] = useState(DEMO_FORECAST.mape)
  const [statusMsg, setStatusMsg] = useState(DEMO_FORECAST.processingText)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const mapApiGranularity = (opt) => (opt === 'hourly' ? 'hourly' : 'daily')
  const mapApiHorizon = (opt) => (opt === 'hourly' ? 24 : opt === 'daily' ? 7 : 14)

  const fetchPrediction = async (opt, allowTrain = false) => {
    setLoading(true)
    setError('')
    const gran = mapApiGranularity(opt)
    const hor = mapApiHorizon(opt)
    try {
      let res
      try {
        res = await predictForecast(gran, hor)
      } catch (err) {
        if (allowTrain || err?.response?.status === 404) {
          await trainForecast(gran)
          res = await predictForecast(gran, hor)
        } else {
          throw err
        }
      }

      const evalPts = (res.evaluation_series || []).slice(-12).map((p) => ({
        label: gran === 'hourly' ? shortTimeLabel(p.timestamp) : p.timestamp.slice(0, 10),
        actual: p.actual_kwh,
        predicted: p.predicted_kwh,
      }))
      const futurePts = (res.predictions || []).slice(0, 12).map((p) => ({
        label: gran === 'hourly' ? shortTimeLabel(p.timestamp) : p.timestamp.slice(0, 10),
        actual: null,
        predicted: p.predicted_kwh,
      }))

      const combined = [...evalPts, ...futurePts]
      if (combined.length) setSeries(combined)

      if (res.predictions?.length) {
        setNextHour(res.predictions[0].predicted_kwh)
        const daySum = res.predictions.slice(0, gran === 'hourly' ? 24 : 1).reduce((acc, p) => acc + p.predicted_kwh, 0)
        setNextDay(Math.round(daySum * 10) / 10)
      }
      setMape(res.metrics?.mape ?? 'N/A')
      setStatusMsg(
        `Forecast generated via ${res.model_name} in ${(res.processing_time_ms / 1000).toFixed(2)} sec`
      )
    } catch (err) {
      setError(err?.response?.data?.detail || 'Upload a dataset in Data Management to run real forecasts.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchPrediction(horizonType, false)
  }, [horizonType])

  return (
    <>
      <Topbar
        title="AI Forecasting"
        subtitle="Predict future energy consumption"
        rightContent={
          <button
            type="button"
            className="btn btn-primary"
            disabled={loading}
            onClick={() => fetchPrediction(horizonType, true)}
          >
            <Play size={15} />
            <span>{loading ? 'Running...' : 'Run Forecast'}</span>
          </button>
        }
      />

      <ErrorMessage message={error} />

      <div className="card">
        <div className="card-header">
          <div className="pill-group">
            {['hourly', 'daily', 'weekly'].map((opt) => (
              <button
                key={opt}
                type="button"
                className={`pill-btn${horizonType === opt ? ' active' : ''}`}
                onClick={() => setHorizonType(opt)}
              >
                {opt.charAt(0).toUpperCase() + opt.slice(1)}
              </button>
            ))}
          </div>
          <div style={{ display: 'flex', gap: '16px', fontSize: '12.5px' }}>
            <span style={{ color: '#22d3ee' }}>● Actual</span>
            <span style={{ color: '#a855f7' }}>● Predicted</span>
          </div>
        </div>

        <ForecastChart data={series} height={275} />
      </div>

      <div className="grid-3">
        <div className="card">
          <div className="kpi-label">Next Interval</div>
          <div className="kpi-value" style={{ marginTop: '6px' }}>{formatKwh(nextHour)}</div>
        </div>
        <div className="card">
          <div className="kpi-label">Next 24h / Day</div>
          <div className="kpi-value" style={{ marginTop: '6px' }}>{formatKwh(nextDay)}</div>
        </div>
        <div className="card" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <div className="kpi-label">MAPE</div>
            <div className="kpi-value" style={{ marginTop: '6px' }}>{mape === 'N/A' ? 'N/A' : `${mape}%`}</div>
          </div>
          <CheckCircle2 size={28} color="#10b981" />
        </div>
      </div>

      <div className="status-banner-green">
        <CheckCircle2 size={18} />
        <span>{statusMsg}</span>
      </div>
    </>
  )
}
