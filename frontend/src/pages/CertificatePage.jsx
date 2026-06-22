import { useEffect, useState } from 'react'
import { Award, Download, CheckCircle, Star, ArrowLeft } from 'lucide-react'
import { progressAPI } from '../services/api.js'
import { useNavigate } from 'react-router-dom'

export default function CertificatePage() {
  const [stats, setStats] = useState(null)
  const navigate = useNavigate()
  const user = JSON.parse(localStorage.getItem('user') || '{}')

  useEffect(() => {
    progressAPI.getDashboard().then(res => setStats(res.data))
  }, [])

  const isCompleted = stats?.onboarding_completed || false
  const today = new Date().toLocaleDateString('uz-UZ', { year: 'numeric', month: 'long', day: 'numeric' })

  return (
    <div style={{ animation: 'fadeIn 0.4s ease' }}>
      <div style={{ marginBottom: '28px' }}>
        <h1 className="section-title" style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Award size={24} color="var(--gold)" /> Onboarding Sertifikati
        </h1>
        <p className="section-sub">Barcha modullarni yakunlaganingizdan so'ng sertifikat beriladi</p>
      </div>

      {!isCompleted ? (
        <div className="card" style={{ textAlign: 'center', padding: '60px 40px' }}>
          <div style={{ width: '80px', height: '80px', borderRadius: '50%', background: 'rgba(245,158,11,0.1)', border: '2px solid rgba(245,158,11,0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 20px' }}>
            <Award size={36} color="var(--gold)" />
          </div>
          <h2 style={{ fontSize: '20px', fontWeight: '700', marginBottom: '10px' }}>Sertifikat hali tayyor emas</h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '24px', maxWidth: '400px', margin: '0 auto 24px' }}>
            Barcha {stats?.total_modules || 5} ta modulni yakunlash va testlardan o'tish kerak.<br />
            Hozircha <strong style={{ color: 'var(--primary-light)' }}>{stats?.completed_modules || 0}/{stats?.total_modules || 5}</strong> ta modul tugallangan.
          </p>
          <div className="progress-bar" style={{ height: '8px', maxWidth: '300px', margin: '0 auto 24px' }}>
            <div className="progress-fill" style={{ width: `${stats?.overall_progress_percentage || 0}%`, height: '8px' }} />
          </div>
          <button className="btn btn-primary" onClick={() => navigate('/modules')}>
            Modullarni davom ettirish
          </button>
        </div>
      ) : (
        <div>
          {/* Certificate */}
          <div id="certificate" style={{
            background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%)',
            border: '2px solid var(--gold)',
            borderRadius: '24px',
            padding: '60px',
            textAlign: 'center',
            position: 'relative',
            overflow: 'hidden',
            marginBottom: '24px',
            boxShadow: '0 0 60px rgba(245,158,11,0.2)',
          }}>
            {/* Decorative elements */}
            <div style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, background: 'radial-gradient(ellipse at center, rgba(245,158,11,0.05) 0%, transparent 70%)', pointerEvents: 'none' }} />
            <div style={{ position: 'absolute', top: '20px', left: '20px', opacity: 0.3 }}>
              {[...Array(5)].map((_, i) => <Star key={i} size={12} color="var(--gold)" fill="var(--gold)" style={{ margin: '2px' }} />)}
            </div>
            <div style={{ position: 'absolute', top: '20px', right: '20px', opacity: 0.3 }}>
              {[...Array(5)].map((_, i) => <Star key={i} size={12} color="var(--gold)" fill="var(--gold)" style={{ margin: '2px' }} />)}
            </div>

            {/* Logo */}
            <div style={{ width: '72px', height: '72px', borderRadius: '20px', background: 'var(--gradient-gold)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 24px', boxShadow: '0 0 30px rgba(245,158,11,0.4)' }}>
              <Award size={36} color="#fff" />
            </div>

            <p style={{ fontSize: '13px', color: 'var(--gold)', letterSpacing: '3px', textTransform: 'uppercase', marginBottom: '8px', fontWeight: '600' }}>Onboarding Sertifikati</p>
            <h1 style={{ fontSize: '32px', fontWeight: '800', color: 'var(--text-primary)', marginBottom: '16px' }}>Tabriklaymiz! 🎉</h1>

            <p style={{ fontSize: '15px', color: 'var(--text-secondary)', marginBottom: '8px' }}>Ushbu sertifikat</p>
            <p style={{ fontSize: '28px', fontWeight: '700', color: 'var(--gold)', marginBottom: '8px' }}>{user.full_name}</p>
            <p style={{ fontSize: '15px', color: 'var(--text-secondary)', marginBottom: '24px', maxWidth: '500px', margin: '0 auto 24px', lineHeight: 1.7 }}>
              Bank AI Onboarding Coach dasturini muvaffaqiyatli yakunlaganligini va barcha bo'lim testlaridan o'tganligini tasdiqlaydi.
            </p>

            <div style={{ display: 'flex', justifyContent: 'center', gap: '24px', marginBottom: '28px', flexWrap: 'wrap' }}>
              {['KYC', 'AML', 'Bank Mahsulotlari', 'Mijozlar Xizmati', 'Xavfsizlik'].map(cat => (
                <div key={cat} style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '13px', color: 'var(--success)' }}>
                  <CheckCircle size={14} /> {cat}
                </div>
              ))}
            </div>

            <p style={{ fontSize: '13px', color: 'var(--text-muted)' }}>Berilgan sana: {today}</p>

            <div style={{ width: '80px', height: '2px', background: 'var(--gradient-gold)', margin: '20px auto 0' }} />
            <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '12px' }}>Build with AI EdTech Hackathon 2026</p>
          </div>

          <div style={{ display: 'flex', gap: '12px', justifyContent: 'center' }}>
            <button className="btn btn-secondary" onClick={() => navigate('/dashboard')}>
              <ArrowLeft size={16} /> Dashboard
            </button>
            <button className="btn btn-primary" onClick={() => window.print()}>
              <Download size={16} /> Yuklab olish
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
