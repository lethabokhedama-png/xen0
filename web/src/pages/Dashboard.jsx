import { useEffect, useState } from 'react'
import { fetchScans, fetchTools } from '../api/client'
import { Activity, Crosshair, CheckCircle, XCircle, Clock, Zap } from 'lucide-react'

const STATUS_COLOR = {
  completed: 'var(--green)',
  failed:    'var(--red)',
  running:   'var(--cyan)',
  pending:   'var(--yellow)',
  cancelled: 'var(--muted)',
}

function StatCard({ label, value, icon: Icon, color }) {
  return (
    <div className="rounded p-4 border flex items-center gap-4"
      style={{ background: 'var(--panel)', borderColor: 'var(--border)' }}>
      <div className="p-2 rounded" style={{ background: 'rgba(0,255,110,0.06)', color: color || 'var(--green)' }}>
        <Icon size={18} />
      </div>
      <div>
        <div className="text-2xl font-display font-bold" style={{ color: color || 'var(--green)' }}>{value}</div>
        <div className="text-xs tracking-widest" style={{ color: 'var(--muted)' }}>{label}</div>
      </div>
    </div>
  )
}

export default function Dashboard() {
  const [scans, setScans] = useState([])
  const [tools, setTools] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([fetchScans(), fetchTools()])
      .then(([s, t]) => { setScans(s); setTools(t.tools || []) })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  const counts = scans.reduce((acc, s) => {
    acc[s.status] = (acc[s.status] || 0) + 1
    return acc
  }, {})

  const recent = [...scans].reverse().slice(0, 8)

  return (
    <div className="p-6">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-1">
          <span className="text-xs tracking-widest" style={{ color: 'var(--muted)' }}>// SYSTEM STATUS</span>
          <span className="w-2 h-2 rounded-full animate-pulse" style={{ background: 'var(--green)' }} />
          <span className="text-xs" style={{ color: 'var(--green)' }}>ONLINE</span>
        </div>
        <h1 className="text-3xl font-display font-bold tracking-wide glow" style={{ color: 'var(--green)' }}>
          DASHBOARD
        </h1>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-8">
        <StatCard label="TOTAL SCANS"  value={scans.length}              icon={Crosshair}   />
        <StatCard label="COMPLETED"    value={counts.completed || 0}     icon={CheckCircle} color="var(--green)"  />
        <StatCard label="RUNNING"      value={counts.running || 0}       icon={Activity}    color="var(--cyan)"   />
        <StatCard label="FAILED"       value={counts.failed || 0}        icon={XCircle}     color="var(--red)"    />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Recent scans */}
        <div className="lg:col-span-2 rounded border" style={{ background: 'var(--panel)', borderColor: 'var(--border)' }}>
          <div className="px-4 py-3 border-b flex items-center gap-2" style={{ borderColor: 'var(--border)' }}>
            <Clock size={13} style={{ color: 'var(--muted)' }} />
            <span className="text-xs tracking-widest font-display font-semibold" style={{ color: 'var(--muted)' }}>
              RECENT SCANS
            </span>
          </div>
          {loading ? (
            <div className="p-6 text-xs" style={{ color: 'var(--muted)' }}>Loading<span className="cursor" /></div>
          ) : recent.length === 0 ? (
            <div className="p-6 text-xs" style={{ color: 'var(--muted)' }}>
              No scans yet — run <span style={{ color: 'var(--green)' }}>x0 scan run</span> or use the Scans page.
            </div>
          ) : (
            <div className="divide-y" style={{ borderColor: 'var(--border)' }}>
              {recent.map(s => (
                <div key={s.id} className="px-4 py-3 flex items-center justify-between hover:bg-opacity-50 transition-colors"
                  style={{ '--tw-bg-opacity': 0.5 }}>
                  <div className="flex items-center gap-3">
                    <span className="w-2 h-2 rounded-full shrink-0" style={{ background: STATUS_COLOR[s.status] || 'var(--muted)' }} />
                    <div>
                      <div className="text-xs font-display font-semibold" style={{ color: 'var(--text)' }}>
                        {s.tool.toUpperCase()} → {s.target.length > 28 ? s.target.slice(0, 28) + '…' : s.target}
                      </div>
                      <div className="text-xs mt-0.5" style={{ color: 'var(--muted)' }}>
                        {s.created_at?.slice(0, 19).replace('T', ' ')}
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    {s.total_findings > 0 && (
                      <span className="text-xs px-2 py-0.5 rounded" style={{ background: 'rgba(255,55,55,0.15)', color: 'var(--red)' }}>
                        {s.total_findings} findings
                      </span>
                    )}
                    <span className="text-xs font-display font-semibold tracking-widest"
                      style={{ color: STATUS_COLOR[s.status] || 'var(--muted)' }}>
                      {s.status.toUpperCase()}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Tools panel */}
        <div className="rounded border" style={{ background: 'var(--panel)', borderColor: 'var(--border)' }}>
          <div className="px-4 py-3 border-b flex items-center gap-2" style={{ borderColor: 'var(--border)' }}>
            <Zap size={13} style={{ color: 'var(--muted)' }} />
            <span className="text-xs tracking-widest font-display font-semibold" style={{ color: 'var(--muted)' }}>
              REGISTERED TOOLS
            </span>
          </div>
          <div className="p-3 flex flex-col gap-1">
            {loading ? (
              <div className="p-3 text-xs" style={{ color: 'var(--muted)' }}>Loading<span className="cursor" /></div>
            ) : tools.map(t => {
              const CAT_COLOR = { network: 'var(--cyan)', web: 'var(--green)', recon: 'var(--yellow)', exploit: 'var(--red)' }
              return (
                <div key={t.name} className="flex items-center justify-between px-3 py-2 rounded"
                  style={{ background: 'rgba(0,255,110,0.03)', border: '1px solid var(--border)' }}>
                  <span className="text-xs font-display font-bold" style={{ color: 'var(--text)' }}>
                    {t.name.toUpperCase()}
                  </span>
                  <span className="text-xs px-2 py-0.5 rounded" style={{
                    background: `${CAT_COLOR[t.category] || 'var(--muted)'}18`,
                    color: CAT_COLOR[t.category] || 'var(--muted)',
                  }}>
                    {t.category}
                  </span>
                </div>
              )
            })}
          </div>
        </div>

      </div>
    </div>
  )
}