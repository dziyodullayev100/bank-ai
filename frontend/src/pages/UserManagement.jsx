import { useState, useEffect } from 'react'
import { useLocation } from 'react-router-dom'
import {
  Users, Plus, RefreshCw, Power, PowerOff,
  ShieldCheck, AlertCircle, Copy, Check,
  LayoutDashboard, FileText, Shuffle, Settings, Bell, Shield, Key
} from 'lucide-react'
import api from '../services/api.js'

const departments = [
  'Kreditlash', 'Depozit', 'Mijozlar xizmati',
  'Moliya', 'IT', 'Xavfsizlik', 'HR', 'KYC/AML', 'Boshqaruv'
]

function genPassword() {
  const chars = 'ABCDEFGHJKMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789@#!'
  return Array.from({ length: 10 }, () => chars[Math.floor(Math.random() * chars.length)]).join('')
}

function StatCard({ icon, label, value, color = 'var(--primary)' }) {
  return (
    <div className="stat-card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
        <div style={{ width: 36, height: 36, borderRadius: 10, background: `${color}18`, display: 'flex', alignItems: 'center', justifyContent: 'center', color }}>
          {icon}
        </div>
        <span className="stat-label">{label}</span>
      </div>
      <div className="stat-value">{value}</div>
    </div>
  )
}

export default function UserManagement() {
  const location = useLocation()
  // Determine active view from URL
  const view = location.pathname.includes('audit')
    ? 'audit'
    : location.pathname.includes('employees')
      ? 'employees'
      : location.pathname.includes('settings')
        ? 'settings'
        : 'home'

  const [users, setUsers]  = useState([])
  const [auditLogs, setAuditLogs] = useState([])
  const [loading, setLoading] = useState(true)

  // filter
  const [filter, setFilter] = useState('all') // all | active | blocked | pending

  // modals
  const [showCreate, setShowCreate] = useState(false)
  const [createForm, setCreateForm] = useState({ employee_id: '', full_name: '', department: '', role: 'employee', password: genPassword() })
  const [createResult, setCreateResult] = useState(null)
  const [createError, setCreateError] = useState('')
  const [createLoading, setCreateLoading] = useState(false)

  const [resetModal, setResetModal] = useState(null)
  const [resetPassword, setResetPassword] = useState(genPassword())
  const [resetError, setResetError] = useState('')
  const [resetLoading, setResetLoading] = useState(false)

  const [copied, setCopied] = useState(false)
  const [error, setError] = useState('')

  const fetchData = async () => {
    setLoading(true)
    try {
      const [uRes, lRes] = await Promise.all([
        api.get('/auth/admin/users'),
        api.get('/auth/admin/audit-logs'),
      ])
      setUsers(uRes.data)
      setAuditLogs(lRes.data)
    } catch {
      setError("Ma'lumotlarni yuklashda xatolik")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchData() }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    setCreateError('')
    setCreateLoading(true)
    try {
      const payload = { ...createForm, temporary_password: createForm.password }
      const res = await api.post('/auth/admin/create-user', payload)
      setCreateResult({ ...res.data, temporary_password: createForm.password })
      fetchData()
    } catch (err) {
      setCreateError(err.response?.data?.detail || "Foydalanuvchi yaratishda xatolik")
    } finally {
      setCreateLoading(false)
    }
  }

  const handleToggle = async (userId) => {
    try { await api.post(`/auth/admin/toggle-status/${userId}`); fetchData() }
    catch (err) { alert(err.response?.data?.detail || "Holat o'zgartirishda xatolik") }
  }

  const handleReset = async (e) => {
    e.preventDefault()
    setResetError('')
    setResetLoading(true)
    try {
      await api.post(`/auth/admin/reset-password/${resetModal.id}`, { new_temporary_password: resetPassword })
      alert(`✅ Yangi vaqtinchalik parol: "${resetPassword}" — xodimga bering!`)
      setResetModal(null)
      fetchData()
    } catch (err) {
      setResetError(err.response?.data?.detail || "Reset qilishda xatolik")
    } finally {
      setResetLoading(false)
    }
  }

  const copy = (t) => { navigator.clipboard.writeText(t); setCopied(true); setTimeout(() => setCopied(false), 2000) }

  const closeCreate = () => {
    setShowCreate(false); setCreateResult(null); setCreateError('')
    setCreateForm({ employee_id: '', full_name: '', department: '', role: 'employee', password: genPassword() })
  }

  // Stats
  const total   = users.length
  const active  = users.filter(u => u.is_active).length
  const blocked = users.filter(u => !u.is_active).length
  const pending = users.filter(u => u.must_change_password).length

  const filtered = users.filter(u => {
    if (filter === 'active')  return u.is_active && !u.must_change_password
    if (filter === 'blocked') return !u.is_active
    if (filter === 'pending') return u.must_change_password
    return true
  })

  // Audit icon
  const auditIcon = (action) => {
    if (action?.includes('login'))     return { icon: '🟢', bg: 'rgba(78,222,163,0.10)' }
    if (action?.includes('block') || action?.includes('deactivate')) return { icon: '🔴', bg: 'rgba(239,68,68,0.10)' }
    if (action?.includes('reset') || action?.includes('password'))   return { icon: '🔑', bg: 'rgba(245,158,11,0.10)' }
    if (action?.includes('logout'))    return { icon: '🚪', bg: 'rgba(100,116,139,0.10)' }
    return { icon: 'ℹ️', bg: 'rgba(37,99,235,0.10)' }
  }

  // ─── View-specific page titles/subtitles ──────────────────────────────────
  const pageInfo = {
    home:      { title: 'Boshqaruv Paneli',   sub: "Xodimlar ma'lumotlari va tizim faolligi" },
    employees: { title: 'Xodimlar',            sub: 'Barcha xodimlar ro\'yxati va boshqaruvi' },
    audit:     { title: 'Audit Jurnali',       sub: 'Tizimdagi barcha xavfsizlik hodisalari' },
    settings:  { title: 'Sozlamalar',          sub: 'Admin panel konfiguratsiyasi' },
  }
  const { title: pageTitle, sub: pageSub } = pageInfo[view]

  // ─── Reusable blocks ───────────────────────────────────────────────────────
  const StatsBlock = () => (
    <div className="grid-4" style={{ marginBottom: 28 }}>
      <StatCard icon={<Users size={18} />} label="Jami Xodimlar" value={total} />
      <StatCard icon={<LayoutDashboard size={18} />} label="Faol Xodimlar" value={active} color="var(--success)" />
      <StatCard icon={<PowerOff size={18} />} label="Bloklangan" value={blocked} color="var(--danger)" />
      <StatCard icon={<FileText size={18} />} label="Kirish Kutilmoqda" value={pending} color="var(--warning)" />
    </div>
  )

  const EmployeesBlock = () => (
    <div className="glass" style={{ padding: 0, overflow: 'hidden', marginBottom: 28 }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '16px 20px', borderBottom: '1px solid var(--border)' }}>
        <h2 style={{ fontSize: 16, fontWeight: 700, color: 'var(--on-surface)' }}>Xodimlar Ro'yxati</h2>
        <div className="chip-group">
          {[
            { key: 'all',     label: 'Hammasi' },
            { key: 'active',  label: 'Faol' },
            { key: 'blocked', label: 'Bloklangan' },
            { key: 'pending', label: 'Kirish Kutilmoqda' },
          ].map(f => (
            <button key={f.key} className={`chip ${filter === f.key ? 'active' : ''}`} onClick={() => setFilter(f.key)}>
              {f.label}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div style={{ padding: 40, textAlign: 'center' }}><span className="loader" /></div>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>Xodim ID</th>
              <th>Ism Familiya</th>
              <th>Lavozim</th>
              <th>Holat</th>
              <th>Qo'shilgan Sana</th>
              <th>Amallar</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map(u => {
              const initials = (u.full_name || 'X').split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2)
              return (
                <tr key={u.id}>
                  <td><span className="emp-id">{u.employee_id}</span></td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <div className="avatar" style={{ width: 30, height: 30, fontSize: 11 }}>{initials}</div>
                      <span style={{ fontWeight: 500, color: 'var(--on-surface)' }}>{u.full_name}</span>
                    </div>
                  </td>
                  <td>{u.department || '—'}</td>
                  <td>
                    {!u.is_active
                      ? <span className="badge badge-blocked">Bloklangan</span>
                      : u.must_change_password
                        ? <span className="badge badge-pending">Kirish Kutilmoqda</span>
                        : <span className="badge badge-active">Faol</span>
                    }
                  </td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--text-muted)' }}>
                    {u.created_at ? new Date(u.created_at).toLocaleDateString('uz-UZ') : '—'}
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: 6 }}>
                      <button className="btn btn-secondary btn-sm" title="Parolni yangilash"
                        onClick={() => { setResetModal(u); setResetPassword(genPassword()) }}>
                        <RefreshCw size={12} />
                      </button>
                      <button className={`btn btn-sm ${u.is_active ? 'btn-danger' : 'btn-success'}`}
                        title={u.is_active ? 'Bloklash' : 'Faollashtirish'}
                        onClick={() => handleToggle(u.id)}>
                        {u.is_active ? <PowerOff size={12} /> : <Power size={12} />}
                      </button>
                    </div>
                  </td>
                </tr>
              )
            })}
            {filtered.length === 0 && (
              <tr><td colSpan={6} style={{ padding: 32, textAlign: 'center', color: 'var(--text-muted)' }}>
                Xodimlar topilmadi
              </td></tr>
            )}
          </tbody>
        </table>
      )}

      {!loading && (
        <div style={{ padding: '12px 20px', borderTop: '1px solid var(--border)', fontSize: 12, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
          Jami {total} xodimdan {filtered.length} tasi ko'rsatilmoqda
        </div>
      )}
    </div>
  )

  const AuditBlock = () => (
    <div className="glass" style={{ padding: 0, overflow: 'hidden' }}>
      <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--border)' }}>
        <h2 style={{ fontSize: 16, fontWeight: 700, color: 'var(--on-surface)' }}>Audit Jurnali</h2>
        <p style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 3 }}>
          Tizimdagi barcha xavfsizlik hodisalari va foydalanuvchi harakatlari
        </p>
      </div>
      <div style={{ padding: '8px 20px' }} className="timeline">
        {auditLogs.slice(0, view === 'audit' ? 50 : 10).map(log => {
          const { icon, bg } = auditIcon(log.action)
          return (
            <div key={log.id} className="timeline-item">
              <div className="timeline-icon" style={{ background: bg }}>{icon}</div>
              <div className="timeline-body">
                <div className="timeline-title">
                  Xodim ID: {log.actor_id || '—'} —{' '}
                  <span style={{ color: 'var(--on-surface-variant)' }}>{log.details || log.action}</span>
                </div>
                <div className="timeline-meta">
                  {new Date(log.timestamp).toLocaleString('uz-UZ')}
                  {log.ip && <> · IP: {log.ip}</>}
                </div>
              </div>
            </div>
          )
        })}
        {auditLogs.length === 0 && !loading && (
          <div style={{ padding: 24, textAlign: 'center', color: 'var(--text-muted)', fontSize: 13 }}>
            Audit yozuvlari mavjud emas
          </div>
        )}
      </div>
    </div>
  )

  const SettingsBlock = () => (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
      {/* Security Card */}
      <div className="glass" style={{ padding: 24 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 20 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(37,99,235,0.12)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--primary)' }}>
            <Shield size={20} />
          </div>
          <div>
            <h2 style={{ fontSize: 16, fontWeight: 700, color: 'var(--on-surface)' }}>Xavfsizlik Sozlamalari</h2>
            <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>Tizim xavfsizligi va parol siyosati</p>
          </div>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          {[
            { icon: <Key size={15} />, label: 'Parol eskirish muddati', value: '90 kun' },
            { icon: <Bell size={15} />, label: 'Sessiya vaqti', value: '8 soat (HttpOnly Cookie)' },
            { icon: <Shield size={15} />, label: 'Audit jurnali', value: 'Yoqilgan' },
          ].map((item, i) => (
            <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '12px 16px', background: 'var(--surface-low)', borderRadius: 10, border: '1px solid var(--border)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, color: 'var(--on-surface-variant)' }}>
                {item.icon} <span style={{ fontSize: 13 }}>{item.label}</span>
              </div>
              <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--on-surface)', fontFamily: 'var(--font-mono)' }}>{item.value}</span>
            </div>
          ))}
        </div>
      </div>
      {/* Stats mini */}
      <div className="glass" style={{ padding: 24 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 16 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(78,222,163,0.12)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--success)' }}>
            <Users size={20} />
          </div>
          <div>
            <h2 style={{ fontSize: 16, fontWeight: 700, color: 'var(--on-surface)' }}>Tizim Holati</h2>
            <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>Joriy foydalanuvchilar statistikasi</p>
          </div>
        </div>
        <div className="grid-4">
          <StatCard icon={<Users size={18} />} label="Jami" value={total} />
          <StatCard icon={<LayoutDashboard size={18} />} label="Faol" value={active} color="var(--success)" />
          <StatCard icon={<PowerOff size={18} />} label="Bloklangan" value={blocked} color="var(--danger)" />
          <StatCard icon={<FileText size={18} />} label="Kutilmoqda" value={pending} color="var(--warning)" />
        </div>
      </div>
    </div>
  )

  return (
    <div className="animate-fade" style={{ maxWidth: 1100, margin: '0 auto' }}>
      {/* ─── Page Header ─── */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 24 }}>
        <div>
          <h1 className="page-title">{pageTitle}</h1>
          <p className="page-subtitle">{pageSub}</p>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <button className="btn btn-secondary btn-sm" onClick={fetchData}><RefreshCw size={14} /></button>
          {(view === 'home' || view === 'employees') && (
            <button id="add-employee-btn" className="btn btn-primary" onClick={() => setShowCreate(true)}>
              <Plus size={15} /> Yangi Xodim
            </button>
          )}
        </div>
      </div>

      {error && <div className="alert alert-error" style={{ marginBottom: 16 }}><AlertCircle size={14} /> {error}</div>}

      {/* ─── View Content ─── */}
      {view === 'home' && (
        <>
          <StatsBlock />
          <EmployeesBlock />
          <AuditBlock />
        </>
      )}
      {view === 'employees' && (
        <>
          <StatsBlock />
          <EmployeesBlock />
        </>
      )}
      {view === 'audit' && <AuditBlock />}
      {view === 'settings' && <SettingsBlock />}

      {/* ─── CREATE USER MODAL ─── */}
      {showCreate && (
        <div className="modal-overlay" onClick={e => e.target === e.currentTarget && !createResult && closeCreate()}>
          <div className="modal animate-fade">
            {createResult ? (
              <div style={{ textAlign: 'center' }}>
                <ShieldCheck size={44} color="var(--success)" style={{ marginBottom: 12 }} />
                <h2 className="modal-title" style={{ marginBottom: 6 }}>Xodim yaratildi!</h2>
                <p style={{ color: 'var(--text-muted)', fontSize: 13, marginBottom: 20 }}>
                  Vaqtinchalik parolni xodimga bering. Bu parol faqat bir marta ko'rsatiladi!
                </p>
                <div style={{ background: 'var(--success-bg)', border: '1px solid var(--success-border)', borderRadius: 12, padding: 20, marginBottom: 16 }}>
                  <p style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4, fontFamily: 'var(--font-mono)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>Xodim ID</p>
                  <p style={{ fontSize: 18, fontWeight: 700, color: 'var(--on-surface)', marginBottom: 14, fontFamily: 'var(--font-mono)' }}>{createResult.employee_id}</p>
                  <p style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 6, fontFamily: 'var(--font-mono)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>Dastlabki Parol</p>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10, justifyContent: 'center' }}>
                    <code style={{ fontFamily: 'var(--font-mono)', fontSize: 20, fontWeight: 800, letterSpacing: 3, color: 'var(--success)' }}>
                      {createResult.temporary_password}
                    </code>
                    <button className="btn btn-secondary btn-sm" onClick={() => copy(createResult.temporary_password)}>
                      {copied ? <Check size={13} /> : <Copy size={13} />}
                    </button>
                  </div>
                </div>
                <p style={{ fontSize: 12, color: 'var(--warning)', marginBottom: 18 }}>
                  ⚠ Sahifa yangilangandan so'ng bu parol ko'rinmaydi!
                </p>
                <button className="btn btn-primary btn-full" onClick={closeCreate}>Yopish</button>
              </div>
            ) : (
              <form onSubmit={handleCreate} style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                <div className="modal-header">
                  <h2 className="modal-title">Yangi Xodim Qo'shish</h2>
                  <button type="button" className="modal-close" onClick={closeCreate}>✕</button>
                </div>

                {createError && <div className="alert alert-error"><AlertCircle size={13} /> {createError}</div>}

                <div className="form-group">
                  <label className="form-label">Xodim ID</label>
                  <input id="new-employee-id" className="form-input form-input-mono" placeholder="Masalan: 10425"
                    value={createForm.employee_id} onChange={e => setCreateForm({ ...createForm, employee_id: e.target.value })} required />
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                  <div className="form-group">
                    <label className="form-label">Ism</label>
                    <input className="form-input" placeholder="Jasur" value={createForm.full_name.split(' ')[0] || ''}
                      onChange={e => setCreateForm({ ...createForm, full_name: e.target.value + ' ' + (createForm.full_name.split(' ')[1] || '') })} />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Familiya</label>
                    <input className="form-input" placeholder="Toshmatov"
                      onChange={e => setCreateForm({ ...createForm, full_name: (createForm.full_name.split(' ')[0] || '') + ' ' + e.target.value })} />
                  </div>
                </div>

                <div className="form-group">
                  <label className="form-label">Lavozim / Bo'lim</label>
                  <select className="form-input" style={{ background: 'var(--surface)', color: 'var(--on-surface)' }}
                    value={createForm.department} onChange={e => setCreateForm({ ...createForm, department: e.target.value })}>
                    <option value="">Tanlang...</option>
                    {departments.map(d => <option key={d} value={d}>{d}</option>)}
                  </select>
                </div>

                <div className="form-group">
                  <label className="form-label">Dastlabki Parol</label>
                  <div style={{ display: 'flex', gap: 8 }}>
                    <input id="temp-password" className="form-input form-input-mono" value={createForm.password} readOnly style={{ flex: 1 }} />
                    <button type="button" className="btn btn-secondary" title="Yangi parol yaratish"
                      onClick={() => setCreateForm({ ...createForm, password: genPassword() })}>
                      <Shuffle size={14} />
                    </button>
                  </div>
                  <div className="alert alert-info" style={{ marginTop: 8, fontSize: 12 }}>
                    ℹ️ Xodim birinchi kirishda parolni majburiy ravishda almashtiradi
                  </div>
                </div>

                <div className="modal-footer">
                  <button type="button" className="btn btn-ghost" onClick={closeCreate}>Bekor Qilish</button>
                  <button id="create-user-btn" type="submit" className="btn btn-primary" disabled={createLoading}>
                    {createLoading ? <span className="loader" style={{ width: 16, height: 16, borderWidth: 2 }} /> : 'Xodim Qo\'shish →'}
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}

      {/* ─── RESET PASSWORD MODAL ─── */}
      {resetModal && (
        <div className="modal-overlay">
          <div className="modal animate-fade" style={{ maxWidth: 400 }}>
            <form onSubmit={handleReset} style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              <div className="modal-header">
                <h2 className="modal-title">🔑 Parolni Yangilash</h2>
                <button type="button" className="modal-close" onClick={() => { setResetModal(null); setResetError('') }}>✕</button>
              </div>
              <p style={{ fontSize: 13, color: 'var(--text-muted)' }}>
                <strong style={{ color: 'var(--on-surface)', fontFamily: 'var(--font-mono)' }}>{resetModal.employee_id}</strong> uchun yangi vaqtinchalik parol
              </p>
              {resetError && <div className="alert alert-error"><AlertCircle size={13} /> {resetError}</div>}
              <div className="form-group">
                <label className="form-label">Yangi Parol</label>
                <div style={{ display: 'flex', gap: 8 }}>
                  <input className="form-input form-input-mono" value={resetPassword} readOnly style={{ flex: 1 }} />
                  <button type="button" className="btn btn-secondary" onClick={() => setResetPassword(genPassword())}><Shuffle size={14} /></button>
                </div>
              </div>
              <div className="modal-footer">
                <button type="button" className="btn btn-ghost" onClick={() => { setResetModal(null); setResetError('') }}>Bekor Qilish</button>
                <button type="submit" className="btn btn-primary" disabled={resetLoading}>
                  {resetLoading ? <span className="loader" style={{ width: 16, height: 16, borderWidth: 2 }} /> : 'Tasdiqlash'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
