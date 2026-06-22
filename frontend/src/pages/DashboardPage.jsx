import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { TrendingUp, BookOpen, MessageCircle, Award, ArrowRight, Target, Lock } from 'lucide-react'
import { progressAPI } from '../services/api.js'
import { RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer, Tooltip } from 'recharts'

const RADAR_FALLBACK = [
  { subject: 'KYC/AML',          value: 0 },
  { subject: 'Texnologiya',       value: 0 },
  { subject: 'Mahsulotlar',       value: 0 },
  { subject: 'Xavfsizlik',        value: 0 },
  { subject: "Xizmat Ko'rsatish", value: 0 },
]

export default function DashboardPage() {
  const [stats,   setStats]   = useState(null)
  const [modules, setModules] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()
  const user = JSON.parse(localStorage.getItem('user') || '{}')

  useEffect(() => {
    Promise.all([progressAPI.getDashboard(), progressAPI.getModules()])
      .then(([statsRes, modRes]) => {
        setStats(statsRes.data)
        setModules(modRes.data.modules || [])
      })
      .finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60vh' }}>
      <div className="loader" />
    </div>
  )

  const progress = stats?.overall_progress_percentage || 0

  // Build radar data from assessment if available
  const radarData = stats?.assessment ? [
    { subject: 'KYC/AML',          value: Math.round((stats.assessment.kyc_score || 0) * 10) },
    { subject: 'Texnologiya',       value: Math.round((stats.assessment.security_score || 0) * 10) },
    { subject: 'Mahsulotlar',       value: Math.round((stats.assessment.products_score || 0) * 10) },
    { subject: 'Xavfsizlik',        value: Math.round((stats.assessment.security_score || 0) * 10) },
    { subject: "Xizmat Ko'rsatish", value: Math.round((stats.assessment.customer_service_score || 0) * 10) },
  ] : RADAR_FALLBACK

  const isDark = document.documentElement.getAttribute('data-theme') !== 'light'

  // Timeline: first 3 modules as learning path
  const timeline = modules.slice(0, 5).map((m, i) => ({
    day:    i === 0 ? 'Kun 1-3' : i === 1 ? 'Kun 4-7' : i === 2 ? 'Kun 8-10' : i === 3 ? 'Kun 10-12' : 'Kun 13-14',
    title:  m.title_uz || m.title,
    status: m.status,
    pct:    m.completion_percentage || 0,
  }))

  const statusIcon = (s) => s === 'completed' ? '✅' : s === 'in_progress' ? '🔵' : '🔒'
  const statusColor = (s) => s === 'completed' ? 'var(--success)' : s === 'in_progress' ? 'var(--primary)' : 'var(--text-muted)'

  return (
    <div className="animate-fade" style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>

      {/* ── Header ── */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: 12 }}>
        <div>
          <h1 className="page-title">O'zlashtirish Paneli</h1>
          <p className="page-subtitle">Joriy bilim darajangiz va shaxsiy rivojlanish yo'l xaritangiz</p>
        </div>
        <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
          <div className="glass" style={{ padding: '10px 20px', display: 'flex', gap: 20 }}>
            <div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>O'ZLASHTIRISH</div>
              <div style={{ fontSize: 22, fontWeight: 800, color: 'var(--primary-light)', fontFamily: 'var(--font-mono)', lineHeight: 1.2 }}>
                {progress}% <span style={{ fontSize: 14 }}>↗</span>
              </div>
            </div>
            <div style={{ borderLeft: '1px solid var(--border)', paddingLeft: 20 }}>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>KEYINGI QADAM</div>
              <button className="btn btn-ghost btn-sm" style={{ padding: '4px 0', textTransform: 'none', fontSize: 13 }}
                onClick={() => navigate('/chat')}>
                AI Coach bilan muloqot <ArrowRight size={12} />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* ── Main 2-column ── */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>

        {/* LEFT: Bilim Skaneri */}
        <div className="glass" style={{ padding: 24 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <div>
              <h2 style={{ fontSize: 16, fontWeight: 700, color: 'var(--on-surface)' }}>Bilim Skaneri</h2>
              <p style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>Joriy malaka bo'shliqlari</p>
            </div>
            <span className="live-dot">Live Data</span>
          </div>

          {stats?.assessment ? (
            <ResponsiveContainer width="100%" height={220}>
              <RadarChart data={radarData} outerRadius="75%">
                <PolarGrid stroke="rgba(255,255,255,0.08)" />
                <PolarAngleAxis
                  dataKey="subject"
                  tick={{ fill: 'var(--on-surface-variant)', fontSize: 11 }}
                />
                <Radar
                  name="Sizning darajangiz"
                  dataKey="value"
                  stroke="var(--primary)"
                  fill="var(--primary)"
                  fillOpacity={0.25}
                />
                <Tooltip
                  contentStyle={{
                    background: 'var(--surface-high)',
                    border: '1px solid var(--border)',
                    borderRadius: 8,
                    color: 'var(--on-surface)',
                    fontSize: 12,
                  }}
                />
              </RadarChart>
            </ResponsiveContainer>
          ) : (
            <div style={{ height: 220, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 12 }}>
              <Target size={36} color="var(--text-muted)" />
              <p style={{ fontSize: 13, color: 'var(--text-muted)', textAlign: 'center' }}>
                Bilim skaneri uchun diagnostikadan o'ting
              </p>
              <button className="btn btn-primary btn-sm" onClick={() => navigate('/assessment')}>
                Diagnostikani Boshlash →
              </button>
            </div>
          )}

          <div style={{ display: 'flex', gap: 16, marginTop: 12, fontSize: 12, color: 'var(--text-muted)' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
              <span style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--primary)', display: 'inline-block' }} />
              Sizning darajangiz
            </span>
            <span style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
              <span style={{ width: 8, height: 8, borderRadius: '50%', border: '1.5px dashed var(--success)', display: 'inline-block' }} />
              Kutilayotgan daraja
            </span>
          </div>
        </div>

        {/* RIGHT: Shaxsiy O'quv Yo'li */}
        <div className="glass" style={{ padding: 24 }}>
          <h2 style={{ fontSize: 16, fontWeight: 700, color: 'var(--on-surface)', marginBottom: 4 }}>Shaxsiy O'quv Yo'li</h2>
          <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 18 }}>14 kunlik intensiv dastur</p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            {timeline.length ? timeline.map((item, i) => (
              <div key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: 12, padding: '10px 0', borderBottom: i < timeline.length - 1 ? '1px solid var(--border)' : 'none' }}>
                {/* dot */}
                <div style={{
                  width: 28, height: 28, borderRadius: '50%',
                  background: item.status === 'completed' ? 'var(--success)' : item.status === 'in_progress' ? 'var(--primary)' : 'var(--surface-high)',
                  border: `2px solid ${statusColor(item.status)}`,
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  flexShrink: 0, fontSize: 11,
                }}>
                  {item.status === 'completed' ? '✓' : item.status === 'locked' ? <Lock size={11} /> : ''}
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 3 }}>
                    <span style={{ fontSize: 11, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>{item.day}</span>
                    {item.status === 'in_progress' && (
                      <span style={{ fontSize: 12, fontWeight: 700, color: 'var(--primary-light)' }}>{item.pct}%</span>
                    )}
                  </div>
                  <p style={{ fontSize: 13, fontWeight: 600, color: item.status === 'locked' ? 'var(--text-muted)' : 'var(--on-surface)', marginBottom: item.status === 'in_progress' ? 6 : 0 }}>
                    {item.title}
                  </p>
                  {item.status === 'in_progress' && (
                    <div className="progress-bar" style={{ height: 4 }}>
                      <div className="progress-fill" style={{ width: `${item.pct}%`, height: 4 }} />
                    </div>
                  )}
                </div>
              </div>
            )) : (
              <div style={{ textAlign: 'center', padding: 24, color: 'var(--text-muted)', fontSize: 13 }}>
                O'quv yo'li hali shakllanmagan.<br />
                <button className="btn btn-primary btn-sm" style={{ marginTop: 10 }} onClick={() => navigate('/assessment')}>
                  Diagnostikani Boshlash →
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* ── Quick Actions ── */}
      <div>
        <h3 style={{ fontSize: 15, fontWeight: 700, color: 'var(--on-surface)', marginBottom: 14 }}>Tez Harakatlar</h3>
        <div className="grid-3">
          {[
            { title: "AI Coach bilan suhbatlash", desc: "Bank hujjatlari asosida savol bering", icon: '🤖', path: '/chat', color: 'var(--primary)' },
            { title: "O'quv modullarini ko'ring",  desc: "Barcha materiallar va darslar",        icon: '📚', path: '/modules', color: 'var(--success)' },
            { title: "Test topshiring",             desc: "Bilimingizni sinab ko'ring",           icon: '✅', path: '/modules', color: 'var(--warning)' },
          ].map((a, i) => (
            <button key={i} className="glass" onClick={() => navigate(a.path)}
              style={{ cursor: 'pointer', textAlign: 'left', padding: 20, border: 'none', width: '100%', transition: 'all 0.2s', display: 'block' }}>
              <span style={{ fontSize: 28, marginBottom: 10, display: 'block' }}>{a.icon}</span>
              <p style={{ fontSize: 14, fontWeight: 600, color: 'var(--on-surface)', marginBottom: 4 }}>{a.title}</p>
              <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>{a.desc}</p>
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
