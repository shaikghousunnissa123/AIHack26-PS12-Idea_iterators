import api from './api'

export async function trainForecast(granularity = 'hourly') {
  const res = await api.post('/api/forecasting/train', { granularity })
  return res.data
}

export async function predictForecast(granularity = 'hourly', horizon = null) {
  const payload = horizon ? { granularity, horizon } : { granularity }
  const res = await api.post('/api/forecasting/predict', payload)
  return res.data
}

export async function getForecastStatus(granularity = 'hourly') {
  const res = await api.get('/api/forecasting/status', {
    params: { granularity },
  })
  return res.data
}
