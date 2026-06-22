import { useState, useEffect } from 'react'
import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import {
  LayoutDashboard, BookOpen, MessageCircle, Award,
  LogOut, Target, Users, FileText, Settings, Moon, Sun,
  Menu, X, AlertTriangle, Clock
} from 'lucide-react'
import { authAPI } from '../services/api.js'

export default function Layout() {
  const navigate = useNavigate()
  const user = JSON.parse(localStorage.getItem('user') || '{}')
  const isAdmin = user.role === 'admin'

  const [theme, setTheme] = useState(() => localStorage.getItem('theme') || 'dark')
  const [isSidebarOpen, setIsSidebarOpen] = useState(false)
  const [showIdleModal, setShowIdleModal] = useState(false)
  const [idleTimer, setIdleTimer] = useState(null)
  const [warningTimer, setWarningTimer] = useState(null)

  const IDLE_TIMEOUT = 15 * 60 * 1000 // 15 minutes
  const WARNING_BEFORE = 60 * 1000    // 1 minute warning

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('theme', theme)
  }, [theme])

  // --- Inactivity Timeout (Idle Timer) ---
  useEffect(() => {
    const handleActivity = () => {
      if (showIdleModal) return
      resetTimers()
    }

    const resetTimers = () => {
      if (idleTimer) clearTimeout(idleTimer)
      if (warningTimer) clearTimeout(warningTimer)

      // Start warning timer
      setWarningTimer(setTimeout(() => {
        setShowIdleModal(true)
      }, IDLE_TIMEOUT - WARNING_BEFORE))

      // Start auto-logout timer
      setIdleTimer(setTimeout(() => {
        logout()
      }, IDLE_TIMEOUT))
    }

    // Initial start
    resetTimers()

    // Activity listeners
    const events = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart']
    events.forEach(evt => window.addEventListener(evt, handleActivity))

    return () => {
      if (idleTimer) clearTimeout(idleTimer)
      if (warningTimer) clearTimeout(warningTimer)
      events.forEach(evt => window.removeEventListener(evt, handleActivity))
    }
  }, [showIdleModal])

  const logout = async () => {
    try {
      await authAPI.logout()
    } catch (err) {
      console.error('Logout error:', err)
    }
    localStorage.removeItem('user')
    navigate('/login')
  }

  const toggleTheme = () => setTheme(t => t === 'dark' ? 'light' : 'dark')

  // Initials for avatar
  const initials = (user.full_name || 'X')
    .split(' ')
    .map(w => w[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)

  return (
    <div className="layout-root">
      {/* ── Mobile Overlay ── */}
      {isSidebarOpen && (
        <div className="sidebar-overlay" onClick={() => setIsSidebarOpen(false)} />
      )}

      {/* ── Navbar ── */}
      <nav className="navbar">
        <button 
          className="theme-toggle mobile-only-flex" 
          style={{ marginRight: 8 }}
          onClick={() => setIsSidebarOpen(!isSidebarOpen)}
        >
          {isSidebarOpen ? <X size={20} /> : <Menu size={20} />}
        </button>

        <NavLink to="/" className="navbar-brand" style={{ textDecoration: 'none' }}>
          <div style={{
            width: 32, height: 32, borderRadius: 8,
            background: 'linear-gradient(135deg, #2563eb, #60a5fa)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            flexShrink: 0,
          }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
              <path d="M9 3H5a2 2 0 00-2 2v4m6-6h10a2 2 0 012 2v4M9 3v18m0 0h10a2 2 0 002-2V9M9 21H5a2 2 0 01-2-2V9m0 0h18" stroke="white" strokeWidth="2" strokeLinecap="round" />
            </svg>
          </div>
          <span style={{ color: 'var(--on-surface)', fontWeight: 700 }}>Bank AI</span>
          <span style={{ color: 'var(--text-muted)', fontWeight: 400, fontSize: 12 }}>
            {isAdmin ? 'Admin Panel' : 'Xodim Portali'}
          </span>
        </NavLink>

        <div className="navbar-end">
          {/* Theme toggle */}
          <button id="theme-toggle" className="theme-toggle" onClick={toggleTheme} title={theme === 'dark' ? 'Yorug\' rejim' : 'Qorongu rejim'}>
            {theme === 'dark' ? <Moon size={16} /> : <Sun size={16} />}
          </button>

          {/* User info */}
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <div className="avatar" style={{ width: 32, height: 32, fontSize: 11 }}>{initials}</div>
            <span style={{ fontSize: 13, color: 'var(--on-surface-variant)', maxWidth: 120, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
              {user.full_name || 'Xodim'}
            </span>
          </div>

          <button id="logout-btn" className="btn btn-secondary btn-sm" onClick={logout}>
            <LogOut size={13} /> Chiqish
          </button>
        </div>
      </nav>

      <div className="layout-body">
        {/* ── Sidebar ── */}
        <aside className={`sidebar ${isSidebarOpen ? 'open' : ''}`} onClick={(e) => {
          // Close on link click for mobile
          if (e.target.closest('a')) setIsSidebarOpen(false)
        }}>
          {/* Employee nav */}
          {!isAdmin && (
            <>
              <NavLink to="/dashboard" id="nav-dashboard" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
                <LayoutDashboard size={17} /> O'zlashtirish Paneli
              </NavLink>
              <NavLink to="/assessment" id="nav-assessment" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
                <Target size={17} /> Bilim Skaneri
              </NavLink>
              <NavLink to="/modules" id="nav-modules" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
                <BookOpen size={17} /> O'quv Modullari
              </NavLink>
              <NavLink to="/chat" id="nav-chat" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
                <MessageCircle size={17} /> RAG Coach
              </NavLink>
              <NavLink to="/certificate" id="nav-certificate" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
                <Award size={17} /> Sertifikat
              </NavLink>
            </>
          )}

          {/* Admin nav */}
          {isAdmin && (
            <>
              <NavLink to="/admin/users" id="nav-users" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
                <LayoutDashboard size={17} /> Bosh Sahifa
              </NavLink>
              <NavLink to="/admin/employees" id="nav-employees" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
                <Users size={17} /> Xodimlar
              </NavLink>
              <NavLink to="/admin/audit" id="nav-audit" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
                <FileText size={17} /> Audit Jurnali
              </NavLink>
              <NavLink to="/admin/settings" id="nav-settings" className={({ isActive }) => `sidebar-item ${isActive ? 'active' : ''}`}>
                <Settings size={17} /> Sozlamalar
              </NavLink>
            </>
          )}

          {/* Footer */}
          <div className="sidebar-footer">
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '0 4px', marginBottom: 10 }}>
              <div className="avatar" style={{ width: 30, height: 30, fontSize: 11 }}>{initials}</div>
              <div>
                <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--on-surface)', lineHeight: 1.2 }}>
                  {user.full_name || 'Xodim'}
                </div>
                <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>
                  {isAdmin ? 'Administrator' : 'Xodim'}
                </div>
              </div>
            </div>
            <button className="sidebar-item" onClick={logout} style={{ color: 'var(--danger)' }}>
              <LogOut size={16} /> Chiqish
            </button>
          </div>
        </aside>

        {/* ── Main ── */}
        <main className="main-content">
          <Outlet />
        </main>
      </div>

      {/* ── Inactivity Modal ── */}
      {showIdleModal && (
        <div className="modal-overlay">
          <div className="modal animate-slide" style={{ maxWidth: 400, textAlign: 'center' }}>
            <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 16 }}>
              <div style={{ 
                width: 60, height: 60, borderRadius: '50%', background: 'var(--warning-bg)', 
                display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--warning)'
              }}>
                <Clock size={32} />
              </div>
            </div>
            <h3 style={{ fontSize: 20, fontWeight: 700, marginBottom: 12 }}>Seans muddati tugayapti</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: 14, lineHeight: 1.5, marginBottom: 24 }}>
              Siz uzoq vaqt harakatsiz qoldingiz. Xavfsizlik nuqtai nazaridan, 
              sizning sessiyangiz 1 daqiqadan so'ng avtomatik yopiladi.
            </p>
            <div style={{ display: 'flex', gap: 12 }}>
              <button className="btn btn-primary btn-full" onClick={() => setShowIdleModal(false)}>
                DAVOM ETISH
              </button>
              <button className="btn btn-secondary btn-full" onClick={logout}>
                CHIQISH
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
