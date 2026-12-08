
import api from './api'

function handleError(error) {
  const message =
    error.response?.data?.detail ||
    error.response?.data?.message ||
    error.message ||
    'Something went wrong'

  throw new Error(
    typeof message === 'string'
      ? message
      : JSON.stringify(message)
  )
}

export async function uploadDataset(file) {
  try {
    const formData = new FormData()
    formData.append('file', file)

    const res = await api.post('/api/data/upload', formData)
    return res.data
  } catch (error) {
    handleError(error)
  }
}

export async function listDatasets() {
  try {
    const res = await api.get('/api/data/datasets')
    return res.data
  } catch (error) {
    handleError(error)
  }
}

export async function selectDataset(filename) {
  try {
    const res = await api.post('/api/data/select', { filename })
    return res.data
  } catch (error) {
    handleError(error)
  }
}

export async function getDatasetPreview(limit = 15) {
  try {
    const res = await api.get('/api/data/preview', {
      params: { limit },
    })
    return res.data
  } catch (error) {
    handleError(error)
  }
}

export async function getDatasetStats() {
  try {
    const res = await api.get('/api/data/stats')
    return res.data
  } catch (error) {
    handleError(error)
  }
}

export async function getActiveDataset() {
  try {
    const res = await api.get('/api/data/active')
    return res.data
  } catch (error) {
    handleError(error)
  }
}
