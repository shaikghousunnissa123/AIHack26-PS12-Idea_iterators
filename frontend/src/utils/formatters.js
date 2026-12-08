export function formatKwh(val) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—'
  return `${Number(val).toLocaleString('en-IN', { maximumFractionDigits: 1 })} kWh`
}

export function formatInr(val) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—'
  return `₹ ${Number(val).toLocaleString('en-IN', { maximumFractionDigits: 0 })}`
}

export function formatKg(val) {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return '—'
  return `${Number(val).toLocaleString('en-IN', { maximumFractionDigits: 1 })} kg`
}

export function shortTimeLabel(isoStr) {
  if (!isoStr) return ''
  const d = new Date(isoStr)
  if (Number.isNaN(d.getTime())) return String(isoStr).slice(0, 10)
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}
