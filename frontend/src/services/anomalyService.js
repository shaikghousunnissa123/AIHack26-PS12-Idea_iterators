import api from './api'

export async function detectAnomalies(sensitivity = null, granularity = 'hourly') {
  const payload = sensitivity ? { sensitivity, granularity } : { granularity }
  const res = await api.post('/api/anomalies/detect', payload)
  return res.data
}
