import { useEffect, useState } from 'react'
import { fetchScans, reportJsonUrl, reportHtmlUrl } from '../api/client'
import { FileText, Download, ExternalLink, AlertTriangle } from 'lucide-react'

const STATUS_COLOR = {
  completed: 'var(--green)',
  failed:    'var(--red)',
  running:   'var(--cyan)',
  pending:   'var(--yellow)',
  cancelled: 'var(--muted)',
}

export default function Reports() {
  const [scans, setScans]   = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError]   = useState(null)

  useEffect(() => {
    fetchScans()
      .then(s => setScans(s.filter(j => j.status === 'completed' || j.status === 'failed')))
      .catch(() => setError('Could not connect to API.'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="p-6">
      {/* Header */}
      <div className="mb-6">
        <div className="text-xs tracking-widest mb-1" style={{ color: 'var(--muted)' }}>// SCAN REPORTS</div>
        <h1 className="text-3xl font-display font-bold tracking-wide glow" style={{ color: 'var(--green)' }}>REPORTS</h1>
      </div>

      {error && (
        <div className="flex items-center gap-2 text-xs px-4 py-3 rounded mb-4"
          style={{ background: 'rgba(255,58,58,0.08)', border: '1px solid rgba(255,58,58,0.2)', color: 'var(--red)' }}>
          <AlertTriangle size={13} />
          {error}
        </div>
      )}

      {loading ? (
        <div className="text-xs" style={{ color: 'var(--muted)' }}>Loading<span className="cursor" /></div>
      ) : scans.length === 0 ? (
        <div className="rounded border p-8 text-center"
          style={{ background: 'var(--panel)', borderColor: 'var(--border)' }}>
          <FileText size={32} className="mx-auto mb-3" style={{ color: 'var(--muted)' }} />
          <div className="text-xs" style={{ color: 'var(--muted)' }}>
            No completed scans yet. Run a scan first to generate reports.
          </div>
        </div>
      ) : (
        <div className="rounded border overflow-hidden" style={{ background: 'var(--panel)', borderColor: 'var(--border)' }}>
          {/* Table header */}
          <div className="grid grid-cols-12 px-4 py-2 border-b text-xs tracking-widest font-display font-semibold"
            style={{ borderColor: 'var(--border)', color: 'var(--muted)', background: 'var(--surface)' }}>
            <div className="col-span-1">STATUS</div>
            <div className="col-span-2">TOOL</div>
            <div className="col-span-4">TARGET</div>
            <div className="col-span-2">DATE</div>
            <div className="col-span-1 text-right">FINDINGS</div>
            <div className="col-span-2 text-right">DOWNLOAD</div>
          </div>

          {/* Rows */}
          <div className="divide-y" style={{ borderColor: 'var(--border)' }}>
            {scans.map(s => (
              <div key={s.id}
                className="grid grid-cols-12 px-4 py-3 items-center text-xs hover:bg-opacity-50 transition-colors"
                style={{ '--hover-bg': 'rgba(0,255,110,0.02)' }}>

                {/* Status dot */}
                <div className="col-span-1 flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full" style={{ background: STATUS_COLOR[s.status] }} />
                  <span className="font-display font-semibold text-xs tracking-widest"
                    style={{ color: STATUS_COLOR[s.status] }}>
                    {s.status.slice(0, 4).toUpperCase()}
                  </span>
                </div>

                {/* Tool */}
                <div className="col-span-2 font-display font-bold" style={{ color: 'var(--text)' }}>
                  {s.tool.toUpperCase()}
                </div>

                {/* Target */}
                <div className="col-span-4 font-mono" style={{ color: 'var(--muted)' }}>
                  {s.target.length > 38 ? s.target.slice(0, 38) + '…' : s.target}
                </div>

                {/* Date */}
                <div className="col-span-2 font-mono" style={{ color: 'var(--muted)' }}>
                  {s.created_at?.slice(0, 10)}
                </div>

                {/* Findings */}
                <div className="col-span-1 text-right">
                  {s.total_findings > 0 ? (
                    <span className="px-2 py-0.5 rounded text-xs"
                      style={{ background: 'rgba(255,58,58,0.12)', color: 'var(--red)' }}>
                      {s.total_findings}
                    </span>
                  ) : (
                    <span style={{ color: 'var(--muted)' }}>—</span>
                  )}
                </div>

                {/* Download buttons */}
                <div className="col-span-2 flex items-center justify-end gap-2">
                  <a
                    href={reportJsonUrl(s.id)}
                    download
                    className="flex items-center gap-1 px-2 py-1 rounded text-xs font-display font-semibold tracking-wider transition-all hover:opacity-80"
                    style={{ background: 'rgba(0,229,255,0.08)', border: '1px solid rgba(0,229,255,0.2)', color: 'var(--cyan)' }}
                    title="Download JSON report"
                  >
                    <Download size={10} />
                    JSON
                  </a>
                  <a
                    href={reportHtmlUrl(s.id)}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-1 px-2 py-1 rounded text-xs font-display font-semibold tracking-wider transition-all hover:opacity-80"
                    style={{ background: 'rgba(0,255,110,0.08)', border: '1px solid rgba(0,255,110,0.2)', color: 'var(--green)' }}
                    title="View HTML report"
                  >
                    <ExternalLink size={10} />
                    HTML
                  </a>
                </div>

              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}