import { useEffect, useState } from 'react'
import { fetchTools } from '../api/client'
import { Wrench, Shield, Globe, Network, Crosshair, AlertTriangle } from 'lucide-react'

const CATEGORY_META = {
  network: { color: 'var(--cyan)',   icon: Network,   label: 'NETWORK'  },
  web:     { color: 'var(--green)',  icon: Globe,     label: 'WEB'      },
  recon:   { color: 'var(--yellow)', icon: Crosshair, label: 'RECON'    },
  exploit: { color: 'var(--red)',    icon: Shield,    label: 'EXPLOIT'  },
}

const TOOL_HINTS = {
  nmap:       'Profiles: quick | full | service | stealth | udp | vuln | os',
  sqlmap:     'Options: level (1-5), risk (1-3), dbs, dump, dbms, cookie',
  ffuf:       'Modes: dir | vhost | param — wordlist, threads, extensions',
  nikto:      'Options: port, ssl, tuning, proxy, auth, timeout',
  nuclei:     'Severity: info | low | medium | high | critical — tags, templates',
  gobuster:   'Modes: dir | dns | vhost | fuzz — wordlist, threads, extensions',
  metasploit: 'Modes: module | auxiliary | payload | search — module, rhosts, lhost',
}

export default function Tools() {
  const [tools, setTools]     = useState([])
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError]     = useState(null)

  useEffect(() => {
    fetchTools()
      .then(t => { setTools(t.tools || []); setSelected((t.tools || [])[0]?.name || null) })
      .catch(() => setError('Could not connect to API.'))
      .finally(() => setLoading(false))
  }, [])

  const active = tools.find(t => t.name === selected)
  const meta   = active ? (CATEGORY_META[active.category] || {}) : {}
  const Icon   = meta.icon || Wrench

  return (
    <div className="p-6">
      {/* Header */}
      <div className="mb-6">
        <div className="text-xs tracking-widest mb-1" style={{ color: 'var(--muted)' }}>// TOOL REGISTRY</div>
        <h1 className="text-3xl font-display font-bold tracking-wide glow" style={{ color: 'var(--green)' }}>TOOLS</h1>
      </div>

      {error && (
        <div className="flex items-center gap-2 text-xs px-4 py-3 rounded mb-4"
          style={{ background: 'rgba(255,58,58,0.08)', border: '1px solid rgba(255,58,58,0.2)', color: 'var(--red)' }}>
          <AlertTriangle size={13} /> {error}
        </div>
      )}

      {loading ? (
        <div className="text-xs" style={{ color: 'var(--muted)' }}>Loading<span className="cursor" /></div>
      ) : (
        <div className="grid grid-cols-12 gap-4">

          {/* Tool list */}
          <div className="col-span-4 flex flex-col gap-1">
            {tools.map(t => {
              const m = CATEGORY_META[t.category] || {}
              const isActive = selected === t.name
              return (
                <button
                  key={t.name}
                  onClick={() => setSelected(t.name)}
                  className="flex items-center justify-between px-4 py-3 rounded text-left transition-all"
                  style={{
                    background: isActive ? 'rgba(0,255,110,0.07)' : 'var(--panel)',
                    border: `1px solid ${isActive ? 'var(--green2)' : 'var(--border)'}`,
                    boxShadow: isActive ? '0 0 10px rgba(0,255,110,0.1)' : 'none',
                  }}
                >
                  <div>
                    <div className="text-xs font-display font-bold tracking-widest"
                      style={{ color: isActive ? 'var(--green)' : 'var(--text)' }}>
                      {t.name.toUpperCase()}
                    </div>
                    <div className="text-xs mt-0.5" style={{ color: 'var(--muted)' }}>
                      {t.display_name}
                    </div>
                  </div>
                  <span className="text-xs px-2 py-0.5 rounded font-display font-semibold tracking-wider"
                    style={{
                      background: `${m.color || 'var(--muted)'}18`,
                      color: m.color || 'var(--muted)',
                      border: `1px solid ${m.color || 'var(--muted)'}30`,
                    }}>
                    {(m.label || t.category).toUpperCase()}
                  </span>
                </button>
              )
            })}
          </div>

          {/* Tool detail */}
          {active && (
            <div className="col-span-8 rounded border p-6"
              style={{ background: 'var(--panel)', borderColor: 'var(--border)' }}>

              {/* Title */}
              <div className="flex items-center gap-4 mb-6 pb-5 border-b" style={{ borderColor: 'var(--border)' }}>
                <div className="p-3 rounded" style={{ background: `${meta.color || 'var(--green)'}12`, border: `1px solid ${meta.color || 'var(--green)'}30` }}>
                  <Icon size={22} style={{ color: meta.color || 'var(--green)' }} />
                </div>
                <div>
                  <div className="text-2xl font-display font-bold tracking-wide glow-sm"
                    style={{ color: 'var(--green)' }}>
                    {active.display_name.toUpperCase()}
                  </div>
                  <div className="text-xs font-mono mt-0.5" style={{ color: 'var(--muted)' }}>
                    {active.name} — {active.category}
                  </div>
                </div>
                {active.requires_root && (
                  <span className="ml-auto text-xs px-3 py-1 rounded font-display font-semibold tracking-wider"
                    style={{ background: 'rgba(255,58,58,0.1)', color: 'var(--red)', border: '1px solid rgba(255,58,58,0.25)' }}>
                    REQUIRES ROOT
                  </span>
                )}
              </div>

              {/* Description */}
              <div className="mb-6">
                <div className="text-xs tracking-widest mb-2 font-display font-semibold" style={{ color: 'var(--muted)' }}>
                  DESCRIPTION
                </div>
                <p className="text-sm leading-relaxed" style={{ color: 'var(--text)' }}>
                  {active.description}
                </p>
              </div>

              {/* Options hint */}
              {TOOL_HINTS[active.name] && (
                <div className="mb-6">
                  <div className="text-xs tracking-widest mb-2 font-display font-semibold" style={{ color: 'var(--muted)' }}>
                    OPTIONS
                  </div>
                  <div className="px-4 py-3 rounded text-xs font-mono"
                    style={{ background: '#020407', border: '1px solid var(--border)', color: 'var(--green2)', lineHeight: 1.7 }}>
                    {TOOL_HINTS[active.name]}
                  </div>
                </div>
              )}

              {/* CLI example */}
              <div>
                <div className="text-xs tracking-widest mb-2 font-display font-semibold" style={{ color: 'var(--muted)' }}>
                  CLI EXAMPLE
                </div>
                <div className="px-4 py-3 rounded text-xs font-mono"
                  style={{ background: '#020407', border: '1px solid var(--border)', color: 'var(--cyan)', lineHeight: 1.7 }}>
                  <span style={{ color: 'var(--green)' }}>$</span>{' '}
                  x0 scan run --tool {active.name} --target &lt;target&gt; --save
                </div>
              </div>

            </div>
          )}
        </div>
      )}
    </div>
  )
}