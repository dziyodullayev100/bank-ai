import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Lock, User, AlertCircle, Shield, Eye, EyeOff } from 'lucide-react'
import { authAPI } from '../services/api.js'

export default function LoginPage() {
  const [role, setRole] = useState('employee')       // 'employee' | 'admin'
  const [form, setForm] = useState({ employeeId: '', password: '' })
  const [showPw, setShowPw] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  // Theme dari localStorage
  useEffect(() => {
    const saved = localStorage.getItem('theme') || 'dark'
    document.documentElement.setAttribute('data-theme', saved)
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await authAPI.login(form.employeeId, form.password)
      localStorage.setItem('user', JSON.stringify({
        id: res.data.user_id,
        full_name: res.data.full_name,
        role: res.data.role,
        must_change_password: res.data.must_change_password,
        onboarding_completed: res.data.onboarding_completed,
      }))
      if (res.data.must_change_password) {
        navigate('/change-password')
      } else if (res.data.role === 'admin') {
        navigate('/admin/users')
      } else {
        navigate('/dashboard')
      }
    } catch (err) {
      const detail = err.response?.data?.detail
      setError(detail || "Employee ID yoki parol noto'g'ri")
    } finally {
      setLoading(false)
    }
  }

  const isAdmin = role === 'admin'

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
      {/* Ambient glow */}
      <div style={{ position: 'fixed', inset: 0, pointerEvents: 'none', zIndex: 0 }}>
        <div style={{ position: 'absolute', top: '-15%', left: '50%', transform: 'translateX(-50%)', width: '600px', height: '400px', borderRadius: '50%', background: 'radial-gradient(circle, rgba(37,99,235,0.10) 0%, transparent 70%)' }} />
      </div>

      <div className="animate-fade" style={{ width: '100%', maxWidth: '420px', position: 'relative', zIndex: 1 }}>

        {/* Role Toggle */}
        <div style={{
          display: 'flex',
          background: 'var(--surface-low)',
          border: '1px solid var(--border)',
          borderRadius: '999px',
          padding: '4px',
          marginBottom: '28px',
          width: 'fit-content',
          margin: '0 auto 28px',
        }}>
          <button
            id="toggle-employee"
            onClick={() => setRole('employee')}
            style={{
              display: 'flex', alignItems: 'center', gap: '6px',
              padding: '8px 20px', borderRadius: '999px', border: 'none', cursor: 'pointer',
              fontSize: '13px', fontWeight: '600', transition: 'all 0.2s',
              background: !isAdmin ? 'var(--primary)' : 'transparent',
              color: !isAdmin ? '#fff' : 'var(--text-muted)',
              fontFamily: 'var(--font-ui)',
            }}
          >
            <User size={14} /> Xodim
          </button>
          <button
            id="toggle-admin"
            onClick={() => setRole('admin')}
            style={{
              display: 'flex', alignItems: 'center', gap: '6px',
              padding: '8px 20px', borderRadius: '999px', border: 'none', cursor: 'pointer',
              fontSize: '13px', fontWeight: '600', transition: 'all 0.2s',
              background: isAdmin ? 'var(--primary)' : 'transparent',
              color: isAdmin ? '#fff' : 'var(--text-muted)',
              fontFamily: 'var(--font-ui)',
            }}
          >
            <Shield size={14} /> Admin
          </button>
        </div>

        {/* Logo & Heading */}
        <div style={{ textAlign: 'center', marginBottom: '28px' }}>
          <div style={{
            width: '64px', height: '64px',
            borderRadius: '16px',
            background: isAdmin
              ? 'linear-gradient(135deg, #1d4ed8 0%, #1e40af 100%)'
              : 'linear-gradient(135deg, #2563eb 0%, #60a5fa 100%)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            margin: '0 auto 14px',
            boxShadow: `0 0 32px ${isAdmin ? 'rgba(29,78,216,0.40)' : 'rgba(37,99,235,0.35)'}`,
            border: '1px solid rgba(255,255,255,0.12)',
          }}>
            {isAdmin ? <Shield size={28} color="#fff" /> : <User size={28} color="#fff" />}
          </div>
          <h1 style={{ fontSize: '24px', fontWeight: '800', color: 'var(--on-surface)', marginBottom: '5px' }}>
            Bank AI
          </h1>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)' }}>
            {isAdmin ? 'Boshqaruv Paneli' : 'Onboarding Tizimi'}
          </p>
        </div>

        {/* Card */}
        <div className="glass-2" style={{ padding: '28px' }}>
          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>

            {error && (
              <div className="alert alert-error animate-fade">
                <AlertCircle size={14} /> {error}
              </div>
            )}

            {/* Employee/Admin ID field */}
            <div className="form-group">
              <label className="form-label">
                {isAdmin ? 'Admin Login' : 'Xodim ID Raqami'}
              </label>
              <div style={{ position: 'relative' }}>
                <User size={15} style={{ position: 'absolute', left: '13px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                <input
                  id="employee-id"
                  className="form-input form-input-mono"
                  style={{ paddingLeft: '40px' }}
                  placeholder={isAdmin ? 'admin' : 'Masalan: 10425'}
                  value={form.employeeId}
                  onChange={e => setForm({ ...form, employeeId: e.target.value })}
                  autoComplete="username"
                  required
                />
              </div>
            </div>

            {/* Password field */}
            <div className="form-group">
              <label className="form-label">Parol</label>
              <div style={{ position: 'relative' }}>
                <Lock size={15} style={{ position: 'absolute', left: '13px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                <input
                  id="password"
                  type={showPw ? 'text' : 'password'}
                  className="form-input"
                  style={{ paddingLeft: '40px', paddingRight: '42px' }}
                  placeholder="••••••••"
                  value={form.password}
                  onChange={e => setForm({ ...form, password: e.target.value })}
                  autoComplete="current-password"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPw(!showPw)}
                  style={{ position: 'absolute', right: '13px', top: '50%', transform: 'translateY(-50%)', background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)', display: 'flex' }}
                >
                  {showPw ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
              </div>
            </div>

            <button
              id="login-btn"
              type="submit"
              className="btn btn-primary btn-full btn-lg"
              disabled={loading}
              style={{ marginTop: '4px' }}
            >
              {loading
                ? <span className="loader" style={{ width: 18, height: 18, borderWidth: 2 }} />
                : 'KIRISH →'
              }
            </button>
          </form>

          <div style={{ marginTop: '20px', borderTop: '1px solid var(--border)', paddingTop: '16px', textAlign: 'center' }}>
            <span style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px', fontSize: '12px', color: 'var(--text-muted)' }}>
              <Shield size={12} />
              {isAdmin
                ? 'Faqat vakolatli xodimlar uchun'
                : 'Xavfsiz ichki kirish'}
            </span>
            {!isAdmin && (
              <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '8px' }}>
                Parolni unutdingizmi? <strong style={{ color: 'var(--primary-light)' }}>Admin bilan bog'laning</strong>
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
