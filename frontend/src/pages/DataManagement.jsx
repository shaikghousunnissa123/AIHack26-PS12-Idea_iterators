
import { useEffect, useRef, useState } from 'react'
import {
  UploadCloud,
  FileCheck2,
  TrendingUp,
  AlertTriangle,
  RefreshCw,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import Topbar from '../components/common/Topbar'
import ErrorMessage from '../components/common/ErrorMessage'
import { DEMO_DATA_INFO } from '../utils/demoData'
import {
  getDatasetPreview,
  getDatasetStats,
  uploadDataset,
} from '../services/dataService'

export default function DataManagement() {
  const fileInputRef = useRef(null)
  const navigate = useNavigate()

  const [info, setInfo] = useState(DEMO_DATA_INFO)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [uploading, setUploading] = useState(false)
  const [dragging, setDragging] = useState(false)

  const refreshActiveDataset = async () => {
    try {
      const [statsRes, prevRes] = await Promise.all([
        getDatasetStats(),
        getDatasetPreview(10),
      ])

      const diag = statsRes.diagnostics || {}
      const missingTotal = Object.values(
        diag.missing_values || {}
      ).reduce((a, b) => a + Number(b || 0), 0)

      setInfo({
        fileName: statsRes.filename || 'Uploaded dataset',
        records: diag.row_count_valid ?? 0,
        dateRange: diag.date_range
          ? `${diag.date_range.start?.slice(0, 10)} to ${diag.date_range.end?.slice(0, 10)}`
          : '—',
        status: 'Valid',
        missingValues: missingTotal,
        duplicateRows: diag.duplicate_rows ?? 0,
        preview: prevRes.rows || [],
      })
    } catch (err) {
      console.error('Dataset refresh failed:', err)
    }
  }

  useEffect(() => {
    refreshActiveDataset()
  }, [])

  const processFile = async (file) => {
    if (!file) return

    setError('')
    setMessage('')

    if (!file.name.toLowerCase().endsWith('.csv')) {
      setError('Please select a CSV file.')
      return
    }

    if (file.size > 25 * 1024 * 1024) {
      setError('File size must be less than 25 MB.')
      return
    }

    setUploading(true)

    try {
      const res = await uploadDataset(file)

      setMessage(
        res.message || `Uploaded '${file.name}' successfully.`
      )

      await refreshActiveDataset()
    } catch (err) {
      setError(
        err?.response?.data?.detail ||
        err?.message ||
        'Failed to upload CSV file.'
      )
    } finally {
      setUploading(false)

      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    }
  }

  const handleFileChange = (e) => {
    processFile(e.target.files?.[0])
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragging(false)
    processFile(e.dataTransfer.files?.[0])
  }

  return (
    <>
      <Topbar
        title="Data Management"
        subtitle="Upload, manage and test your data"
      />

      <ErrorMessage message={error} />

      <div className="card">
        <div
          className="dropzone"
          onDragOver={(e) => {
            e.preventDefault()
            setDragging(true)
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          style={{
            border: dragging
              ? '2px dashed #38bdf8'
              : undefined,
            background: dragging
              ? 'rgba(56, 189, 248, 0.08)'
              : undefined,
          }}
        >
          <UploadCloud size={44} color="#38bdf8" />

          <div style={{ fontSize: '16px', fontWeight: 600 }}>
            Upload Energy Dataset
          </div>

          <div style={{ fontSize: '12.5px', color: '#94a3b8' }}>
            Drag and drop your CSV file here or browse
          </div>

          <input
            ref={fileInputRef}
            type="file"
            accept=".csv,text/csv"
            style={{ display: 'none' }}
            onChange={handleFileChange}
          />

          <button
            type="button"
            className="btn btn-primary"
            disabled={uploading}
            onClick={() => fileInputRef.current?.click()}
          >
            {uploading ? 'Uploading...' : 'Browse Files'}
          </button>

          <div style={{ fontSize: '11.5px', color: '#64748b' }}>
            Supports: CSV (Maximum 25 MB)
          </div>

          {message && (
            <div
              style={{
                fontSize: '12.5px',
                color: '#34d399',
                marginTop: '4px',
              }}
            >
              {message}
            </div>
          )}
        </div>
      </div>

      <div className="grid-2-asym">
        <div className="card" style={{ overflowX: 'auto' }}>
          <div className="card-header">
            <div className="card-title">Data Preview</div>
            <span style={{ fontSize: '12px', color: '#94a3b8' }}>
              First {info.preview?.length || 0} rows
            </span>
          </div>

          <table className="data-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Usage_kWh</th>
                <th>Load_Type</th>
                <th>WeekStatus</th>
              </tr>
            </thead>

            <tbody>
              {(info.preview || []).map((row, i) => (
                <tr key={i}>
                  <td>{row.date}</td>
                  <td>{row.Usage_kWh}</td>
                  <td>{row.Load_Type || '—'}</td>
                  <td>{row.WeekStatus || '—'}</td>
                </tr>
              ))}

              {(!info.preview || info.preview.length === 0) && (
                <tr>
                  <td colSpan="4" style={{ textAlign: 'center' }}>
                    No dataset preview available. Upload a CSV file.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div
          className="card"
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '10px',
          }}
        >
          <div className="card-header" style={{ marginBottom: '2px' }}>
            <div className="card-title">
              <FileCheck2 size={16} color="#10b981" />
              <span>Dataset Info</span>
            </div>
          </div>

          <div className="info-row">
            <span>File Name:</span>
            <strong>{info.fileName || '—'}</strong>
          </div>

          <div className="info-row">
            <span>Records:</span>
            <strong>{(info.records || 0).toLocaleString()}</strong>
          </div>

          <div className="info-row">
            <span>Date Range:</span>
            <strong>{info.dateRange || '—'}</strong>
          </div>

          <div className="info-row">
            <span>Missing Values:</span>
            <strong>{info.missingValues ?? 0}</strong>
          </div>

          <div className="info-row">
            <span>Duplicate Records:</span>
            <strong>{info.duplicateRows ?? 0}</strong>
          </div>

          <div className="info-row">
            <span>Status:</span>
            <strong style={{ color: '#34d399' }}>
              ✓ {info.status || 'Waiting for dataset'}
            </strong>
          </div>
        </div>
      </div>

      <div className="grid-3">
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => navigate('/forecasting')}
        >
          <TrendingUp size={16} /> Test Forecast
        </button>

        <button
          type="button"
          className="btn btn-purple"
          onClick={() => navigate('/anomalies')}
        >
          <AlertTriangle size={16} /> Test Anomalies
        </button>

        <button
          type="button"
          className="btn btn-green"
          onClick={() => navigate('/optimisation')}
        >
          <RefreshCw size={16} /> Test Optimisation
        </button>
      </div>
    </>
  )
}
