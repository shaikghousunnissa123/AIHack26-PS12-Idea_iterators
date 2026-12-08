import api, { API_BASE_URL } from './api'

export async function getReportSummary() {
  const res = await api.get('/api/reports/summary')
  return res.data
}

export function getExportReportUrl(format = 'csv') {
  return `${API_BASE_URL}/api/reports/export?format=${format}`
}
