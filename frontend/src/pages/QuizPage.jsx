import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { CheckCircle, XCircle, ChevronRight, ChevronLeft, Trophy } from 'lucide-react'
import { quizAPI } from '../services/api.js'

export default function QuizPage() {
  const { moduleId } = useParams()
  const navigate = useNavigate()
  const [questions, setQuestions] = useState([])
  const [current, setCurrent] = useState(0)
  const [answers, setAnswers] = useState({})
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [showResult, setShowResult] = useState(false)

  useEffect(() => {
    quizAPI.generate(moduleId)
      .then(res => setQuestions(res.data.questions || []))
      .finally(() => setLoading(false))
  }, [moduleId])

  const q = questions[current]
  const progress = questions.length > 0 ? ((current + 1) / questions.length) * 100 : 0

  const handleSubmit = async () => {
    setSubmitting(true)
    try {
      const res = await quizAPI.submit(moduleId, answers)
      setResult(res.data)
      setShowResult(true)
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '60vh' }}><div className="loader" /></div>

  if (showResult && result) return (
    <div style={{ maxWidth: '650px', margin: '0 auto', animation: 'fadeIn 0.5s ease' }}>
      <div className="card" style={{ textAlign: 'center', marginBottom: '24px', background: result.passed ? 'linear-gradient(135deg, rgba(16,185,129,0.1), rgba(6,182,212,0.1))' : 'linear-gradient(135deg, rgba(239,68,68,0.1), rgba(251,146,60,0.1))', border: `1px solid ${result.passed ? 'rgba(16,185,129,0.3)' : 'rgba(239,68,68,0.3)'}` }}>
        {result.passed
          ? <Trophy size={52} color="var(--gold)" style={{ marginBottom: '12px' }} />
          : <XCircle size={52} color="var(--danger)" style={{ marginBottom: '12px' }} />
        }
        <h2 style={{ fontSize: '22px', fontWeight: '700', color: result.passed ? 'var(--success)' : 'var(--danger)', marginBottom: '8px' }}>
          {result.passed ? "O'tdingiz! 🎉" : "Muvaffaqiyatsiz. Qayta urinib ko'ring"}
        </h2>
        <p style={{ fontSize: '32px', fontWeight: '800', color: 'var(--text-primary)', marginBottom: '8px' }}>{result.score?.toFixed(0)}%</p>
        <p style={{ color: 'var(--text-secondary)', fontSize: '13px' }}>
          {result.correct_count} ta to'g'ri / {result.total_questions} ta savoldan
        </p>
        {result.passed && <p style={{ fontSize: '12px', color: 'var(--success)', marginTop: '8px' }}>✅ Keyingi modul ochildi!</p>}
      </div>

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3 style={{ fontSize: '15px', fontWeight: '600', marginBottom: '14px' }}>Natijalar tafsiloti</h3>
        {(result.details || []).map((d, i) => (
          <div key={i} style={{ padding: '10px 0', borderBottom: i < result.details.length - 1 ? '1px solid var(--border)' : 'none', display: 'flex', gap: '10px' }}>
            <div style={{ marginTop: '2px' }}>
              {d.is_correct ? <CheckCircle size={16} color="var(--success)" /> : <XCircle size={16} color="var(--danger)" />}
            </div>
            <div>
              <p style={{ fontSize: '13px', color: 'var(--text-primary)', marginBottom: '4px' }}>{d.question}</p>
              {!d.is_correct && <p style={{ fontSize: '12px', color: 'var(--text-muted)' }}>To'g'ri: <span style={{ color: 'var(--success)' }}>{d.correct_answer}</span> | Sizniki: <span style={{ color: 'var(--danger)' }}>{d.user_answer}</span></p>}
              {d.explanation && <p style={{ fontSize: '12px', color: 'var(--text-secondary)', marginTop: '4px', fontStyle: 'italic' }}>{d.explanation}</p>}
            </div>
          </div>
        ))}
      </div>

      <div style={{ display: 'flex', gap: '10px' }}>
        <button className="btn btn-secondary" style={{ flex: 1 }} onClick={() => { setShowResult(false); setCurrent(0); setAnswers({}); setResult(null); }}>
          Qayta urinish
        </button>
        <button className="btn btn-primary" style={{ flex: 1 }} onClick={() => navigate('/modules')}>
          Modullarga qaytish <ChevronRight size={16} />
        </button>
      </div>
    </div>
  )

  return (
    <div style={{ maxWidth: '650px', margin: '0 auto', animation: 'fadeIn 0.4s ease' }}>
      <div style={{ marginBottom: '24px' }}>
        <h1 className="section-title">📝 Modul Testi</h1>
        <p className="section-sub">70% va undan yuqori ball olganda modul o'tilgan hisoblanadi</p>
      </div>

      {/* Progress */}
      <div className="card" style={{ marginBottom: '20px', padding: '16px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
          <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>Savol {current + 1} / {questions.length}</span>
          <span style={{ fontSize: '13px', color: q?.difficulty === 'easy' ? 'var(--success)' : q?.difficulty === 'hard' ? 'var(--danger)' : 'var(--gold)', fontWeight: '600', textTransform: 'capitalize' }}>{q?.difficulty}</span>
        </div>
        <div className="progress-bar" style={{ height: '6px' }}>
          <div className="progress-fill" style={{ width: `${progress}%`, height: '6px' }} />
        </div>
      </div>

      {/* Question */}
      <div className="card" style={{ marginBottom: '20px' }}>
        <h2 style={{ fontSize: '16px', fontWeight: '600', lineHeight: 1.5, marginBottom: '20px' }}>{q?.question}</h2>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {(q?.options || []).map((opt, i) => {
            const letter = ['A', 'B', 'C', 'D'][i]
            const isSelected = answers[q?.id] === letter
            return (
              <button key={i} onClick={() => setAnswers(prev => ({ ...prev, [q.id]: letter }))}
                style={{ padding: '12px 16px', borderRadius: '10px', border: `1px solid ${isSelected ? 'var(--primary)' : 'var(--border)'}`, background: isSelected ? 'rgba(26,86,219,0.15)' : 'rgba(255,255,255,0.03)', color: isSelected ? 'var(--primary-light)' : 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer', fontSize: '14px', textAlign: 'left', transition: 'all 0.2s', fontFamily: 'Inter, sans-serif' }}>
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
