import api from './api'

export async function runOptimisation(payload = {}) {
  const res = await api.post('/api/optimisation/run', payload)
  return res.data
}

export async function getSavings() {
  const res = await api.get('/api/optimisation/savings')
  return res.data
}

export async function getEmissions() {
  const res = await api.get('/api/optimisation/emissions')
  return res.data
}
