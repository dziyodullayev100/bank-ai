import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Target, ChevronRight, ChevronLeft, CheckCircle, AlertCircle } from 'lucide-react'
import { assessmentAPI } from '../services/api.js'

export default function AssessmentPage() {
  const [questions, setQuestions] = useState([])
  const [current, setCurrent] = useState(0)
  const [answers, setAnswers] = useState({})
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    assessmentAPI.getQuestions()
      .then(res => setQuestions(res.data.questions || []))
      .finally(() => setLoading(false))
  }, [])

  const q = questions[current]
  const progress = ((current + 1) / questions.length) * 100

  const handleAnswer = (qId, answer) => setAnswers(prev => ({ ...prev, [qId]: answer }))

  const handleSubmit = async () => {
    setSubmitting(true)
    try {
      const res = await assessmentAPI.submit(answers)
      setResult(res.data)
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '60vh' }}><div className="loader" /></div>

  if (result) return (
    <div style={{ maxWidth: '700px', margin: '0 auto', animation: 'fadeIn 0.4s ease' }}>
      <div className="card" style={{ textAlign: 'center', marginBottom: '24px', background: 'linear-gradient(135deg, rgba(26,86,219,0.1) 0%, rgba(14,165,233,0.1) 100%)' }}>
        <CheckCircle size={52} color="var(--success)" style={{ marginBottom: '12px' }} />
        <h2 style={{ fontSize: '22px', fontWeight: '700', marginBottom: '8px' }}>Baholash yakunlandi!</h2>
        <p style={{ color: 'var(--text-secondary)' }}>Umumiy ball: <span style={{ color: 'var(--primary-light)', fontWeight: '700', fontSize: '20px' }}>{result.overall_score?.toFixed(1)}/10</span></p>
      </div>

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '16px' }}>Soha bo'yicha natijalar</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {[
            { label: 'KYC', score: result.kyc_score },
            { label: 'AML', score: result.aml_score },
            { label: 'Bank Mahsulotlari', score: result.products_score },
            { label: 'Mijozlar Xizmati', score: result.customer_service_score },
            { label: 'Xavfsizlik', score: result.security_score },
          ].map((s, i) => (
            <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <span style={{ fontSize: '13px', color: 'var(--text-secondary)', minWidth: '140px' }}>{s.label}</span>
              <div className="progress-bar" style={{ flex: 1, height: '8px' }}>
                <div className="progress-fill" style={{ width: `${(s.score / 10) * 100}%`, height: '8px', background: s.score >= 7 ? 'var(--gradient-success)' : s.score >= 5 ? 'var(--gradient-primary)' : 'linear-gradient(135deg, #ef4444, #fb923c)' }} />
              </div>
              <span style={{ fontSize: '13px', fontWeight: '600', color: s.score >= 7 ? 'var(--success)' : s.score >= 5 ? 'var(--primary-light)' : 'var(--danger)', minWidth: '32px' }}>{s.score?.toFixed(0)}/10</span>
            </div>
          ))}
        </div>
      </div>

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '12px' }}>Shaxsiy o'quv rejangiz ({result.estimated_completion_days} kun)</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {(result.daily_plan || []).slice(0, 5).map((d, i) => (
            <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '12px', padding: '10px', background: 'rgba(255,255,255,0.04)', borderRadius: '8px' }}>
              <div style={{ minWidth: '50px', padding: '4px 8px', background: 'rgba(26,86,219,0.2)', borderRadius: '6px', textAlign: 'center', fontSize: '12px', color: 'var(--primary-light)', fontWeight: '600' }}>{d.day}-kun</div>
              <span style={{ fontSize: '13px', color: 'var(--text-primary)', flex: 1 }}>{d.module_title}</span>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{d.duration_minutes} daq</span>
            </div>
          ))}
        </div>
      </div>

      <button className="btn btn-primary btn-full" onClick={() => navigate('/modules')}>
        O'qishni boshlash <ChevronRight size={16} />
      </button>
    </div>
  )

  return (
    <div style={{ maxWidth: '650px', margin: '0 auto', animation: 'fadeIn 0.4s ease' }}>
      <div style={{ marginBottom: '28px' }}>
        <h1 className="section-title" style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Target size={24} color="var(--primary-light)" /> Bilim Baholash
        </h1>
        <p className="section-sub">5 ta sohada {questions.length} ta savol — bilim darajangizni aniqlaymiz</p>
      </div>

      {/* Progress */}
      <div className="card" style={{ marginBottom: '20px', padding: '16px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
          <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>Savol {current + 1} / {questions.length}</span>
          <span style={{ fontSize: '13px', color: 'var(--primary-light)', fontWeight: '600' }}>{q?.category}</span>
        </div>
        <div className="progress-bar" style={{ height: '6px' }}>
          <div className="progress-fill" style={{ width: `${progress}%`, height: '6px' }} />
        </div>
      </div>

      {/* Question */}
      <div className="card" style={{ marginBottom: '20px' }}>
        <h2 style={{ fontSize: '17px', fontWeight: '600', lineHeight: 1.5, marginBottom: '20px' }}>
          {q?.question}
        </h2>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {(q?.options || []).map((opt, i) => {
            const letter = ['A', 'B', 'C', 'D'][i]
            const isSelected = answers[q?.id] === letter
            return (
              <button
                key={i}
                onClick={() => handleAnswer(q.id, letter)}
                style={{
                  padding: '12px 16px',
                  borderRadius: '10px',
                  border: `1px solid ${isSelected ? 'var(--primary)' : 'var(--border)'}`,
                  background: isSelected ? 'rgba(26,86,219,0.15)' : 'rgba(255,255,255,0.03)',
                  color: isSelected ? 'var(--primary-light)' : 'var(--text-primary)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  cursor: 'pointer',
                  fontSize: '14px',
                  textAlign: 'left',
                  transition: 'all 0.2s',
                  fontFamily: 'Inter, sans-serif',
                }}
              >
                <span style={{ minWidth: '26px', height: '26px', borderRadius: '50%', background: isSelected ? 'var(--primary)' : 'rgba(255,255,255,0.08)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '12px', fontWeight: '700', color: isSelected ? '#fff' : 'var(--text-muted)' }}>{letter}</span>
                {opt}
              </button>
            )
          })}
        </div>
      </div>

      {/* Navigation */}
      <div style={{ display: 'flex', gap: '10px' }}>
        <button className="btn btn-secondary" onClick={() => setCurrent(c => c - 1)} disabled={current === 0} style={{ flex: 1 }}>
          <ChevronLeft size={16} /> Oldingi
        </button>
        {current < questions.length - 1 ? (
          <button className="btn btn-primary" onClick={() => setCurrent(c => c + 1)} disabled={!answers[q?.id]} style={{ flex: 1 }}>
            Keyingi <ChevronRight size={16} />
          </button>
        ) : (
          <button className="btn btn-success" onClick={handleSubmit} disabled={submitting || Object.keys(answers).length < questions.length} style={{ flex: 1 }}>
            {submitting ? <span className="loader" style={{ width: 18, height: 18, borderWidth: 2 }} /> : <><CheckCircle size={16} /> Natijani ko'rish</>}
          </button>
        )}
      </div>
    </div>
  )
}
