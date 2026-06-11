import axios from 'axios'

const BASE_URL = '/api'

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// ── Tools ─────────────────────────────────────────────────────────────────────
export const fetchTools = () => api.get('/tools').then(r => r.data)
export const fetchTool  = (name) => api.get(`/tools/${name}`).then(r => r.data)

// ── Scans ─────────────────────────────────────────────────────────────────────
export const createScan = (payload) => api.post('/scans', payload).then(r => r.data)
export const fetchScans = () => api.get('/scans').then(r => r.data)
export const fetchScan  = (id) => api.get(`/scans/${id}`).then(r => r.data)
export const cancelScan = (id) => api.delete(`/scans/${id}`)

// ── Reports ───────────────────────────────────────────────────────────────────
export const generateReport = (payload) => api.post('/reports', payload).then(r => r.data)
export const reportJsonUrl  = (id) => `${BASE_URL}/reports/${id}/json`
export const reportHtmlUrl  = (id) => `${BASE_URL}/reports/${id}/html`

// ── WebSocket ─────────────────────────────────────────────────────────────────
export const openScanStream = (jobId, onLine, onDone, onError) => {
  const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
  const host = window.location.host
  const ws = new WebSocket(`${protocol}://${host}/ws/scans/${jobId}/stream`)

  ws.onmessage = (e) => {
    try {
      const msg = JSON.parse(e.data)
      if (msg.type === 'line')   onLine?.(msg.line)
      if (msg.type === 'done')   onDone?.(msg)
      if (msg.type === 'error')  onError?.(msg.detail)
    } catch {}
  }

  ws.onerror = () => onError?.('WebSocket connection error')
  return ws
}

export default api