import api from './api'

export async function getEnergySummary(params = {}) {
  const res = await api.get('/api/energy/summary', { params })
  return res.data
}

export async function getEnergySeries(granularity = 'hourly', limit = 48) {
  const res = await api.get('/api/energy/series', {
    params: { granularity, limit },
  })
  return res.data
}

export async function generateSimulatedReading(payload = {}) {
  const res = await api.post('/api/energy/simulated', payload)
  return res.data
}
