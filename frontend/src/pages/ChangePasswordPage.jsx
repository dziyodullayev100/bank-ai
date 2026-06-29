import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Lock, AlertCircle, Eye, EyeOff, CheckCircle, XCircle } from 'lucide-react'
import api from '../services/api.js'

function getStrength(pw) {
  let score = 0
  if (pw.length >= 8)        score++
  if (/\d/.test(pw))         score++
  if (/[A-Z]/.test(pw))      score++
  if (/[^A-Za-z0-9]/.test(pw)) score++
  return score // 0-4
}

const strengthLabel  = ['', "Zaif", "O'rtacha", "Yaxshi", "Kuchli"]
const strengthColor  = ['', 'var(--danger)', 'var(--warning)', '#60a5fa', 'var(--success)']

export default function ChangePasswordPage() {
  const [form, setForm] = useState({ current_password: '', new_password: '', confirm: '' })
  const [showNew,  setShowNew]  = useState(false)
  const [showConf, setShowConf] = useState(false)
  const [error,    setError]    = useState('')
  const [loading,  setLoading]  = useState(false)
  const navigate  = useNavigate()
  const user = JSON.parse(localStorage.getItem('user') || '{}')

  useEffect(() => {
    const saved = localStorage.getItem('theme') || 'dark'
    document.documentElement.setAttribute('data-theme', saved)
    if (!user.must_change_password) navigate('/dashboard')
  }, [])

  const strength  = getStrength(form.new_password)
  const matched   = form.confirm && form.new_password === form.confirm
  const rules     = [
    { ok: form.new_password.length >= 8, label: 'Kamida 8 belgi' },
    { ok: /\d/.test(form.new_password),  label: 'Raqam bo\'lishi shart' },
    { ok: /[A-Z]/.test(form.new_password), label: 'Katta harf bo\'lishi shart' },
  ]
  const allRulesOk = rules.every(r => r.ok)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (form.new_password !== form.confirm) { setError("Parollar mos kelmadi"); return }
    if (!allRulesOk) { setError("Parol talablarni bajarmagani"); return }
    setLoading(true)
    try {
      // 1. Parolni o'zgartirish
      await api.post('/auth/change-password', {
        current_password: form.current_password,
        new_password: form.new_password,
      })

      // 2. /auth/me orqali yangi foydalanuvchi ma'lumotlarini olish
      const meRes = await api.get('/auth/me')
      const freshUser = {
        id: meRes.data.id,
        full_name: meRes.data.full_name,
        role: meRes.data.role,
        must_change_password: false,
        onboarding_completed: meRes.data.onboarding_completed,
      }
      localStorage.setItem('user', JSON.stringify(freshUser))

      // 3. Role ga qarab yo'naltirish
      if (freshUser.role === 'admin') {
        navigate('/admin/users')
      } else {
        navigate('/dashboard')
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Parolni o'zgartirishda xatolik")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      background: 'var(--bg)',
      padding: '24px',
      position: 'relative',
      overflow: 'hidden',
    }}>
      {/* amber glow */}
      <div style={{ position: 'fixed', inset: 0, pointerEvents: 'none', zIndex: 0 }}>
        <div style={{ position: 'absolute', top: '-15%', left: '50%', transform: 'translateX(-50%)', width: '500px', height: '350px', borderRadius: '50%', background: 'radial-gradient(circle, rgba(245,158,11,0.08) 0%, transparent 70%)' }} />
      </div>

      <div className="animate-fade" style={{ width: '100%', maxWidth: '400px', position: 'relative', zIndex: 1 }}>
        {/* Icon */}
        <div style={{ textAlign: 'center', marginBottom: 28 }}>
          <div style={{
            width: 60, height: 60, borderRadius: '50%',
            background: 'rgba(245,158,11,0.12)',
            border: '2px solid rgba(245,158,11,0.35)',
            boxShadow: '0 0 28px rgba(245,158,11,0.20)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            margin: '0 auto 14px',
          }}>
            <Lock size={26} color="var(--warning)" />
          </div>
          <h1 style={{ fontSize: 22, fontWeight: 800, color: 'var(--on-surface)', marginBottom: 6 }}>
            Xush Kelibsiz! Parolingizni O'zgartiring
          </h1>
          <p style={{ fontSize: 13, color: 'var(--text-muted)' }}>
            Xavfsizlik maqsadida birinchi kirishda parolni o'zgartirish majburiy.
          </p>
        </div>

        <div className="glass-2" style={{ padding: 28 }}>
          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            {error && (
              <div className="alert alert-error animate-fade">
                <AlertCircle size={14} /> {error}
              </div>
            )}

            {/* Joriy Parol */}
            <div className="form-group">
              <label className="form-label">Joriy Parol</label>
              <div style={{ position: 'relative' }}>
                <Lock size={15} style={{ position: 'absolute', left: 13, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                <input
                  id="current-password"
                  type="password"
                  className="form-input"
                  style={{ paddingLeft: 40 }}
                  placeholder="Administratordan olgan parol"
                  value={form.current_password}
                  onChange={e => setForm({ ...form, current_password: e.target.value })}
                  required
                />
              </div>
            </div>

            {/* Yangi Parol */}
            <div className="form-group">
              <label className="form-label">Yangi Parol</label>
              <div style={{ position: 'relative' }}>
                <Lock size={15} style={{ position: 'absolute', left: 13, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                <input
                  id="new-password"
                  type={showNew ? 'text' : 'password'}
                  className="form-input"
                  style={{ paddingLeft: 40, paddingRight: 42 }}
                  placeholder="Yangi parolingiz"
                  value={form.new_password}
                  onChange={e => setForm({ ...form, new_password: e.target.value })}
                  required minLength={8}
                />
                <button type="button" onClick={() => setShowNew(!showNew)}
                  style={{ position: 'absolute', right: 13, top: '50%', transform: 'translateY(-50%)', background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)', display: 'flex' }}>
                  {showNew ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
              </div>

              {/* Strength bar */}
              {form.new_password && (
                <div style={{ marginTop: 8 }}>
                  <div className="pw-strength">
                    {[1,2,3,4].map(i => (
                      <div key={i} className={`pw-bar ${i <= strength ? (strength <= 1 ? 'weak' : strength <= 2 ? 'medium' : 'strong') : ''}`} />
                    ))}
                  </div>
                  <p className="pw-label" style={{ color: strengthColor[strength] || 'var(--text-muted)' }}>
                    {strengthLabel[strength]}
                  </p>
                </div>
              )}
            </div>

            {/* Tasdiqlash */}
            <div className="form-group">
              <label className="form-label">Yangi Parolni Tasdiqlang</label>
              <div style={{ position: 'relative' }}>
                <Lock size={15} style={{ position: 'absolute', left: 13, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                <input
                  id="confirm-password"
                  type={showConf ? 'text' : 'password'}
                  className="form-input"
                  style={{ paddingLeft: 40, paddingRight: 42, borderColor: form.confirm ? (matched ? 'var(--success)' : 'var(--danger)') : undefined }}
                  placeholder="Qaytadan kiriting"
                  value={form.confirm}
                  onChange={e => setForm({ ...form, confirm: e.target.value })}
                  required
                />
                <div style={{ position: 'absolute', right: 13, top: '50%', transform: 'translateY(-50%)', display: 'flex', alignItems: 'center', gap: 4 }}>
                  {form.confirm && (matched
                    ? <CheckCircle size={14} color="var(--success)" />
                    : <XCircle size={14} color="var(--danger)" />
                  )}
                  <button type="button" onClick={() => setShowConf(!showConf)}
                    style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)', display: 'flex', marginLeft: 4 }}>
                    {showConf ? <EyeOff size={15} /> : <Eye size={15} />}
                  </button>
                </div>
              </div>
            </div>

            {/* Rules checklist */}
            <div style={{ background: 'rgba(37,99,235,0.06)', border: '1px solid var(--border)', borderRadius: 10, padding: '12px 14px' }}>
              {rules.map((r, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12, color: r.ok ? 'var(--success)' : 'var(--text-muted)', marginBottom: i < rules.length - 1 ? 6 : 0 }}>
                  {r.ok ? <CheckCircle size={13} color="var(--success)" /> : <XCircle size={13} color="var(--text-muted)" />}
                  {r.label}
                </div>
              ))}
            </div>

            <button
              id="change-pw-btn"
              type="submit"
              className="btn btn-primary btn-full btn-lg"
              disabled={loading || !allRulesOk}
              style={{ marginTop: 4 }}
            >
              {loading
                ? <span className="loader" style={{ width: 18, height: 18, borderWidth: 2 }} />
                : "PAROLNI O'ZGARTIRISH →"
              }
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}
