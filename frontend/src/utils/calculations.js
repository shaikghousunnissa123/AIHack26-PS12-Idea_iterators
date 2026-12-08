export function percentOf(part, total) {
  if (!total) return 0
  return Math.round((part / total) * 1000) / 10
}
