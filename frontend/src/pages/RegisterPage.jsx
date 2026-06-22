import { Brain, Lock, ShieldCheck } from 'lucide-react'
import { Link } from 'react-router-dom'

/**
 * Public ro'yxatdan o'tish o'chirilgan.
 * Faqat Admin panel orqali xodimlar yaratiladi (HEMIS uslubi).
 */
export default function RegisterPage() {
  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      background: 'radial-gradient(ellipse at top, #1e293b 0%, #0f172a 70%)',
      padding: '24px',
    }}>
      <div style={{ width: '100%', maxWidth: '420px', textAlign: 'center', animation: 'fadeIn 0.5s ease' }}>
        <div style={{
          width: '72px', height: '72px', borderRadius: '20px',
          background: 'linear-gradient(135deg, #ef4444 0%, #b91c1c 100%)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          margin: '0 auto 20px',
          boxShadow: '0 0 40px rgba(239,68,68,0.3)',
        }}>
          <ShieldCheck size={36} color="#fff" />
        </div>
        <h1 style={{ fontSize: '22px', fontWeight: '800', color: 'var(--text-primary)', marginBottom: '8px' }}>
          Kirish cheklangan
        </h1>
        <p style={{ fontSize: '14px', color: 'var(--text-secondary)', lineHeight: '1.6', marginBottom: '24px' }}>
          Bu tizimga mustaqil ro'yxatdan o'tish mumkin emas.<br />
          Foydalanuvchilar faqat <strong style={{ color: 'var(--primary-light)' }}>Administrator</strong> tomonidan yaratiladi.<br />
          Login va parolingizni administratordan oling.
        </p>
        <div style={{
          padding: '16px', background: 'rgba(26,86,219,0.08)',
          border: '1px solid rgba(26,86,219,0.2)', borderRadius: '12px',
          marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '10px',
          textAlign: 'left',
        }}>
          <Lock size={18} color="var(--primary-light)" style={{ flexShrink: 0 }} />
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
            Administrator bilan bog'lanib, shaxsiy login va parolingizni oling, so'ng tizimga kiring.
          </p>
        </div>
        <Link to="/login" className="btn btn-primary btn-full" style={{ padding: '14px' }}>
          Login sahifasiga o'tish
        </Link>
      </div>
    </div>
  )
}
