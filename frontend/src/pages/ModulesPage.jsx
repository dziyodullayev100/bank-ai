import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { BookOpen, Lock, CheckCircle, Clock, ChevronRight, Play } from 'lucide-react'
import { progressAPI } from '../services/api.js'

export default function ModulesPage() {
  const [modules, setModules] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    progressAPI.getModules()
      .then(res => setModules(res.data.modules || []))
      .finally(() => setLoading(false))
  }, [])

  const statusConfig = {
    completed: { icon: CheckCircle, color: 'var(--success)', label: 'Tugallandi', bg: 'rgba(16,185,129,0.1)', border: 'rgba(16,185,129,0.3)' },
    unlocked: { icon: Play, color: 'var(--primary-light)', label: 'Boshlash', bg: 'rgba(26,86,219,0.1)', border: 'rgba(26,86,219,0.3)' },
    in_progress: { icon: Play, color: 'var(--gold)', label: 'Davom etish', bg: 'rgba(245,158,11,0.1)', border: 'rgba(245,158,11,0.3)' },
    locked: { icon: Lock, color: 'var(--text-muted)', label: 'Qulflangan', bg: 'rgba(100,116,139,0.1)', border: 'rgba(100,116,139,0.2)' },
  }

  const categoryColors = {
    KYC: '#3b82f6',
    AML: '#ef4444',
    Mahsulotlar: '#10b981',
    Mijozlar_xizmati: '#8b5cf6',
    Xavfsizlik: '#f59e0b',
  }

  if (loading) return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '60vh' }}><div className="loader" /></div>

  return (
    <div style={{ animation: 'fadeIn 0.4s ease' }}>
      <div style={{ marginBottom: '28px' }}>
        <h1 className="section-title" style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <BookOpen size={24} color="var(--primary-light)" /> O'quv Modullar
        </h1>
        <p className="section-sub">Barcha onboarding modullarini ketma-ket bajaring</p>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
        {modules.map((m, i) => {
          const cfg = statusConfig[m.status] || statusConfig.locked
          const Icon = cfg.icon
          const isAccessible = m.status !== 'locked'
          return (
            <div key={i} className="card" style={{ border: `1px solid ${cfg.border}`, background: `rgba(15,23,42,0.8)`, cursor: isAccessible ? 'pointer' : 'default', transition: 'all 0.2s' }}
              onClick={() => isAccessible && navigate(`/quiz/${m.module_id}`)}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                {/* Order number */}
                <div style={{ width: '40px', height: '40px', borderRadius: '50%', background: isAccessible ? `${categoryColors[m.category] || 'var(--primary)'}20` : 'rgba(100,116,139,0.1)', border: `2px solid ${isAccessible ? categoryColors[m.category] || 'var(--primary)' : 'var(--border)'}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: '700', fontSize: '15px', color: isAccessible ? categoryColors[m.category] || 'var(--primary-light)' : 'var(--text-muted)', flexShrink: 0 }}>
                  {i + 1}
                </div>

                {/* Module info */}
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                    <span style={{ fontSize: '15px', fontWeight: '600', color: isAccessible ? 'var(--text-primary)' : 'var(--text-muted)' }}>{m.title_uz || m.title}</span>
                    <span style={{ fontSize: '11px', padding: '2px 8px', borderRadius: '20px', background: `${categoryColors[m.category] || 'var(--primary)'}20`, color: categoryColors[m.category] || 'var(--primary-light)', fontWeight: '600' }}>{m.category}</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
                    <span style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <Clock size={11} /> {m.duration_minutes} daqiqa
                    </span>
                    {m.status !== 'locked' && (
                      <div className="progress-bar" style={{ width: '100px', height: '4px' }}>
                        <div className="progress-fill" style={{ width: `${m.completion_percentage}%`, height: '4px' }} />
                      </div>
                    )}
                  </div>
                </div>

                {/* Status */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ fontSize: '12px', color: cfg.color, fontWeight: '500' }}>{cfg.label}</span>
                  <div style={{ padding: '8px', background: cfg.bg, borderRadius: '8px' }}>
                    <Icon size={16} color={cfg.color} />
                  </div>
                  {isAccessible && <ChevronRight size={16} color="var(--text-muted)" />}
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {modules.length === 0 && (
        <div style={{ textAlign: 'center', padding: '60px 20px' }}>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '16px' }}>Hali modullar mavjud emas. Avval bilim baholashni o'tkazing.</p>
          <button className="btn btn-primary" onClick={() => navigate('/assessment')}>Baholashni boshlash</button>
        </div>
      )}
    </div>
  )
}
