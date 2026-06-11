import { useEffect, useRef, useState } from 'react'
import { fetchScans, fetchTools, createScan, cancelScan, openScanStream } from '../api/client'
import { Crosshair, Play, X, ChevronDown, ChevronUp, Terminal } from 'lucide-react'

const STATUS_COLOR = {
  completed: 'var(--green)',
  failed:    'var(--red)',
  running:   'var(--cyan)',
  pending:   'var(--yellow)',
  cancelled: 'var(--muted)',
}

export default function Scans() {
  const [scans, setScans]       = useState([])
  const [tools, setTools]       = useState([])
  const [expanded, setExpanded] = useState(null)
  const [stream, setStream]     = useState({})   // jobId → lines[]
  const [loading, setLoading]   = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError]       = useState(null)
  const wsRef = useRef({})
  const termRef = useRef(null)

  const [form, setForm] = useState({
    tool: 'nmap', target: '', options: '',
  })

  useEffect(() => {
    Promise.all([fetchScans(), fetchTools()])
      .then(([s, t]) => { setScans(s); setTools(t.tools || []) })
      .catch(() => setError('Could not connect to API. Is the backend running?'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    if (termRef.current) termRef.current.scrollTop = termRef.current.scrollHeight
  }, [stream, expanded])

  const handleSubmit = async () => {
    if (!form.target.trim()) return setError('Target is required')
    setError(null)
    setSubmitting(true)

    let options = {}
    if (form.options.trim()) {
      try { options = JSON.parse(form.options) }
      catch { return setError('Options must be valid JSON') }
    }

    try {
      const job = await createScan({ tool: form.tool, target: form.target.trim(), options })
      setScans(prev => [job, ...prev])
      setExpanded(job.id)
      setStream(prev => ({ ...prev, [job.id]: [] }))

      // Open WebSocket stream
      const ws = openScanStream(
        job.id,
        (line) => setStream(prev => ({ ...prev, [job.id]: [...(prev[job.id] || []), line] })),
        (msg)  => {
          setScans(prev => prev.map(s => s.id === job.id ? { ...s, status: msg.status, total_findings: Object.keys(msg.parsed_results || {}).length } : s))
        },
        (err)  => setError(err),
      )
      wsRef.current[job.id] = ws
    } catch (e) {
      setError(e?.response?.data?.detail || 'Failed to create scan')
    } finally {
      setSubmitting(false)
    }
  }

  const handleCancel = async (id) => {
    await cancelScan(id).catch(() => {})
    wsRef.current[id]?.close()
    setScans(prev => prev.map(s => s.id === id ? { ...s, status: 'cancelled' } : s))
  }

  const lineColor = (line) => {
    if (line.startsWith('[X0]')) return 'var(--green)'
    if (line.includes('[+]'))   return 'var(--green2)'
    if (line.includes('[-]') || line.toUpperCase().includes('ERROR')) return 'var(--red)'
    if (line.toUpperCase().includes('WARNING')) return 'var(--yellow)'
    return 'var(--muted)'
  }

  return (
    <div className="p-6">
      {/* Header */}
      <div className="mb-6">
        <div className="text-xs tracking-widest mb-1" style={{ color: 'var(--muted)' }}>// SCAN CONTROL</div>
        <h1 className="text-3xl font-display font-bold tracking-wide glow" style={{ color: 'var(--green)' }}>SCANS</h1>
      </div>

      {/* New scan form */}
      <div className="rounded border mb-6 p-4" style={{ background: 'var(--panel)', borderColor: 'var(--border)' }}>
        <div className="text-xs tracking-widest mb-4 font-display font-semibold" style={{ color: 'var(--muted)' }}>
          ▸ NEW SCAN
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-3">
          {/* Tool select */}
          <div>
            <label className="block text-xs mb-1 tracking-widest" style={{ color: 'var(--muted)' }}>TOOL</label>
            <select
              value={form.tool}
              onChange={e => setForm(f => ({ ...f, tool: e.target.value }))}
              className="w-full px-3 py-2 rounded text-xs font-mono outline-none"
              style={{ background: 'var(--surface)', border: '1px solid var(--border)', color: 'var(--green)' }}
            >
              {tools.map(t => <option key={t.name} value={t.name}>{t.name.toUpperCase()} — {t.category}</option>)}
            </select>
          </div>
          {/* Target */}
          <div>
            <label className="block text-xs mb-1 tracking-widest" style={{ color: 'var(--muted)' }}>TARGET</label>
            <input
              value={form.target}
              onChange={e => setForm(f => ({ ...f, target: e.target.value }))}
              onKeyDown={e => e.key === 'Enter' && handleSubmit()}
              placeholder="192.168.1.1 or https://example.com"
              className="w-full px-3 py-2 rounded text-xs font-mono outline-none placeholder-opacity-40"
              style={{ background: 'var(--surface)', border: '1px solid var(--border)', color: 'var(--text)', '::placeholder': { color: 'var(--muted)' } }}
            />
          </div>
          {/* Options */}
          <div>
            <label className="block text-xs mb-1 tracking-widest" style={{ color: 'var(--muted)' }}>OPTIONS (JSON)</label>
            <input
              value={form.options}
              onChange={e => setForm(f => ({ ...f, options: e.target.value }))}
              placeholder='{"profile":"service"}'
              className="w-full px-3 py-2 rounded text-xs font-mono outline-none"
              style={{ background: 'var(--surface)', border: '1px solid var(--border)', color: 'var(--text)' }}
            />
          </div>
        </div>

        {error && <div className="text-xs mb-3 px-3 py-2 rounded" style={{ background: 'rgba(255,58,58,0.1)', color: 'var(--red)', border: '1px solid rgba(255,58,58,0.3)' }}>{error}</div>}

        <button
          onClick={handleSubmit}
          disabled={submitting}
          className="flex items-center gap-2 px-4 py-2 rounded text-xs font-display font-bold tracking-widest transition-all"
          style={{
            background: submitting ? 'var(--dim)' : 'rgba(0,255,110,0.12)',
            border: '1px solid ' + (submitting ? 'var(--dim)' : 'var(--green2)'),
            color: submitting ? 'var(--muted)' : 'var(--green)',
            cursor: submitting ? 'not-allowed' : 'pointer',
          }}
        >
          <Play size={12} />
          {submitting ? 'LAUNCHING…' : 'LAUNCH SCAN'}
        </button>
      </div>

      {/* Scan list */}
      {loading ? (
        <div className="text-xs" style={{ color: 'var(--muted)' }}>Loading<span className="cursor" /></div>
      ) : scans.length === 0 ? (
        <div className="text-xs" style={{ color: 'var(--muted)' }}>No scans yet.</div>
      ) : (
        <div className="flex flex-col gap-2">
          {scans.map(s => (
            <div key={s.id} className="rounded border overflow-hidden" style={{ background: 'var(--panel)', borderColor: expanded === s.id ? 'var(--green2)' : 'var(--border)' }}>
              {/* Row */}
              <div
                className="flex items-center justify-between px-4 py-3 cursor-pointer hover:bg-opacity-60 transition-colors"
                onClick={() => setExpanded(expanded === s.id ? null : s.id)}
              >
                <div className="flex items-center gap-3">
                  <span className="w-2 h-2 rounded-full shrink-0" style={{ background: STATUS_COLOR[s.status] || 'var(--muted)' }} />
                  <span className="text-xs font-display font-bold" style={{ color: 'var(--text)' }}>
                    {s.tool.toUpperCase()}
                  </span>
                  <span className="text-xs" style={{ color: 'var(--muted)' }}>→</span>
                  <span className="text-xs font-mono" style={{ color: 'var(--text)' }}>
                    {s.target.length > 35 ? s.target.slice(0, 35) + '…' : s.target}
                  </span>
                </div>
                <div className="flex items-center gap-3">
                  {s.total_findings > 0 && (
                    <span className="text-xs px-2 py-0.5 rounded" style={{ background: 'rgba(255,55,55,0.12)', color: 'var(--red)' }}>
                      {s.total_findings} findings
                    </span>
                  )}
                  <span className="text-xs font-display font-semibold tracking-widest"
                    style={{ color: STATUS_COLOR[s.status] || 'var(--muted)', minWidth: 70, textAlign: 'right' }}>
                    {s.status.toUpperCase()}
                  </span>
                  {s.status === 'running' && (
                    <button onClick={e => { e.stopPropagation(); handleCancel(s.id) }}
                      className="p-1 rounded hover:bg-red-900 transition-colors" title="Cancel">
                      <X size={12} style={{ color: 'var(--red)' }} />
                    </button>
                  )}
                  {expanded === s.id ? <ChevronUp size={14} style={{ color: 'var(--muted)' }} /> : <ChevronDown size={14} style={{ color: 'var(--muted)' }} />}
                </div>
              </div>

              {/* Terminal output */}
              {expanded === s.id && (
                <div className="border-t" style={{ borderColor: 'var(--border)' }}>
                  <div className="flex items-center gap-2 px-4 py-2 border-b" style={{ borderColor: 'var(--border)', background: 'var(--surface)' }}>
                    <Terminal size={12} style={{ color: 'var(--muted)' }} />
                    <span className="text-xs tracking-widest" style={{ color: 'var(--muted)' }}>TERMINAL OUTPUT</span>
                    <span className="text-xs ml-auto font-mono" style={{ color: 'var(--muted)' }}>
                      JOB: {s.id.slice(0, 8)}…
                    </span>
                  </div>
                  <div
                    ref={termRef}
                    className="p-4 overflow-y-auto text-xs font-mono leading-5"
                    style={{ background: '#020407', maxHeight: 320, minHeight: 120 }}
                  >
                    {(stream[s.id] || []).length === 0 ? (
                      <span style={{ color: 'var(--muted)' }}>Waiting for output<span className="cursor" /></span>
                    ) : (
                      (stream[s.id] || []).map((line, i) => (
                        <div key={i} style={{ color: lineColor(line) }}>{line}</div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}