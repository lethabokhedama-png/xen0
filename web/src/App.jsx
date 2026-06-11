import { BrowserRouter, Routes, Route, NavLink, Navigate } from 'react-router-dom'
import { Terminal, Crosshair, FileText, Wrench, Activity } from 'lucide-react'
import Dashboard from './pages/Dashboard'
import Scans     from './pages/Scans'
import Reports   from './pages/Reports'
import Tools     from './pages/Tools'

const NAV = [
  { to: '/',        icon: Activity,  label: 'DASHBOARD' },
  { to: '/scans',   icon: Crosshair, label: 'SCANS'     },
  { to: '/reports', icon: FileText,  label: 'REPORTS'   },
  { to: '/tools',   icon: Wrench,    label: 'TOOLS'     },
]

export default function App() {
  return (
    <BrowserRouter>
      <div className="flex h-screen overflow-hidden" style={{ background: 'var(--bg)' }}>

        {/* ── Sidebar ── */}
        <aside className="flex flex-col w-56 shrink-0 border-r" style={{ borderColor: 'var(--border)', background: 'var(--surface)' }}>

          {/* Logo */}
          <div className="flex items-center gap-3 px-5 py-5 border-b" style={{ borderColor: 'var(--border)' }}>
            <Terminal size={20} style={{ color: 'var(--green)' }} />
            <div>
              <div className="text-lg font-display font-bold glow" style={{ color: 'var(--green)', letterSpacing: '0.1em' }}>
                XEN0
              </div>
              <div className="text-xs" style={{ color: 'var(--muted)' }}>X0 // v0.1.0</div>
            </div>
          </div>

          {/* Nav */}
          <nav className="flex flex-col gap-1 p-3 flex-1">
            {NAV.map(({ to, icon: Icon, label }) => (
              <NavLink
                key={to}
                to={to}
                end={to === '/'}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded text-xs font-display font-semibold tracking-widest transition-all duration-150 ${
                    isActive
                      ? 'border-glow-active'
                      : 'hover:border-glow'
                  }`
                }
                style={({ isActive }) => ({
                  color:      isActive ? 'var(--green)' : 'var(--muted)',
                  background: isActive ? 'rgba(0,255,110,0.06)' : 'transparent',
                  border:     isActive ? '1px solid rgba(0,255,110,0.3)' : '1px solid transparent',
                })}
              >
                <Icon size={14} />
                {label}
              </NavLink>
            ))}
          </nav>

          {/* Footer */}
          <div className="px-5 py-4 border-t text-xs" style={{ borderColor: 'var(--border)', color: 'var(--muted)' }}>
            <div>github.com/</div>
            <div style={{ color: 'var(--green2)' }}>lethabokhedama-png</div>
          </div>
        </aside>

        {/* ── Main ── */}
        <main className="flex-1 overflow-y-auto">
          <Routes>
            <Route path="/"        element={<Dashboard />} />
            <Route path="/scans"   element={<Scans />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/tools"   element={<Tools />} />
            <Route path="*"        element={<Navigate to="/" replace />} />
          </Routes>
        </main>

      </div>
    </BrowserRouter>
  )
}