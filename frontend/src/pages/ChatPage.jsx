import { useState, useRef, useEffect } from 'react'
import { Send, Bot, User, BookOpen, FileText, Plus } from 'lucide-react'
import { chatAPI } from '../services/api.js'

const SUGGESTIONS = [
  'KYC/AML qoidalari nima?',
  'Yangi xodimni ishga qabul qilish tartibi?',
  'Shubhali tranzaksiyalar qanday aniqlanadi?',
  'Fishing hujumidan himoya qanday amalga oshiriladi?',
]

const RAG_DOCS = [
  { name: '12-sonli ichki qaror.pdf',   size: '1.2 MB', indexed: true },
  { name: 'Xodimlar_siyosati_2023.pdf', size: '2.4 MB', indexed: false },
  { name: 'Xavfsizlik_qoidalari.docx',  size: '1.1 MB', indexed: false },
]

export default function ChatPage() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: "Assalomu alaykum! Men sizning Bank AI yordamchingizman.\nBugun sizga qanday yordam bera olaman?\n\nMen bankning barcha ichki hujjatlari, yo'riqnomalari va siyosatlari bilan tanishib chiqqanman.",
      source_document: null,
    }
  ])
  const [input,     setInput]     = useState('')
  const [sessionId, setSessionId] = useState(null)
  const [loading,   setLoading]   = useState(false)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const sendMessage = async () => {
    if (!input.trim() || loading) return
    const userMsg = input.trim()
    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: userMsg }])
    setLoading(true)
    try {
      const res = await chatAPI.sendMessage(userMsg, sessionId)
      setSessionId(res.data.session_id)
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: res.data.response,
        source_document: res.data.source_document,
      }])
    } catch {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: "Kechirasiz, hozir xato yuz berdi. Iltimos qayta urinib ko'ring.",
        source_document: null,
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="animate-fade" style={{ display: 'grid', gridTemplateColumns: '1fr 280px', gap: 20, height: 'calc(100vh - 124px)' }}>

      {/* ── Left: Chat ── */}
      <div className="glass" style={{ display: 'flex', flexDirection: 'column', padding: 0, overflow: 'hidden' }}>
        {/* Header */}
        <div style={{ padding: '14px 20px', borderBottom: '1px solid var(--border)', display: 'flex', alignItems: 'center', gap: 10 }}>
          <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--success)', boxShadow: '0 0 8px var(--success)' }} />
          <div>
            <h2 style={{ fontSize: 15, fontWeight: 700, color: 'var(--on-surface)' }}>RAG Coach Workspace</h2>
            <p style={{ fontSize: 11, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>AI Agent Active & Listening</p>
          </div>
        </div>

        {/* Messages */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '20px', display: 'flex', flexDirection: 'column', gap: 14 }}>
          {messages.map((m, i) => (
            <div key={i} className="animate-fade" style={{
              display: 'flex', gap: 10,
              flexDirection: m.role === 'user' ? 'row-reverse' : 'row',
            }}>
              {/* Avatar */}
              <div style={{
                width: 32, height: 32, borderRadius: '50%', flexShrink: 0,
                background: m.role === 'user' ? 'var(--primary)' : 'rgba(37,99,235,0.15)',
                border: m.role === 'user' ? 'none' : '1px solid rgba(37,99,235,0.25)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
              }}>
                {m.role === 'user'
                  ? <User size={14} color="#fff" />
                  : <Bot  size={14} color="var(--primary-light)" />
                }
              </div>

              <div style={{ maxWidth: '72%' }}>
                {/* Bubble */}
                <div style={{
                  padding: '12px 16px',
                  borderRadius: m.role === 'user' ? '16px 4px 16px 16px' : '4px 16px 16px 16px',
                  background: m.role === 'user'
                    ? 'var(--primary)'
                    : 'var(--glass-1-bg)',
                  border: m.role === 'user' ? 'none' : '1px solid var(--border)',
                  fontSize: 13.5,
                  lineHeight: 1.65,
                  color: 'var(--on-surface)',
                  whiteSpace: 'pre-wrap',
                  backdropFilter: m.role !== 'user' ? 'blur(8px)' : 'none',
                }}>
                  {m.content}
                </div>
                {/* Source badge */}
                {m.source_document && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: 5, marginTop: 6, fontSize: 11, color: 'var(--primary-light)', fontFamily: 'var(--font-mono)' }}>
                    <BookOpen size={10} />
                    Manba: {m.source_document}
                  </div>
                )}
              </div>
            </div>
          ))}

          {/* Thinking dots */}
          {loading && (
            <div style={{ display: 'flex', gap: 10 }}>
              <div style={{ width: 32, height: 32, borderRadius: '50%', background: 'rgba(37,99,235,0.15)', border: '1px solid rgba(37,99,235,0.25)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                <Bot size={14} color="var(--primary-light)" />
              </div>
              <div style={{ padding: '13px 18px', background: 'var(--glass-1-bg)', border: '1px solid var(--border)', borderRadius: '4px 16px 16px 16px' }}>
                <div style={{ display: 'flex', gap: 5 }}>
                  {[0,1,2].map(j => (
                    <div key={j} style={{ width: 7, height: 7, borderRadius: '50%', background: 'var(--primary-light)', animation: `pulse 1.3s ease ${j * 0.22}s infinite` }} />
                  ))}
                </div>
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        {/* Suggestions (first load) */}
        {messages.length === 1 && (
          <div style={{ padding: '0 20px 10px', display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {SUGGESTIONS.map((s, i) => (
              <button key={i} className="chip" onClick={() => setInput(s)}>{s}</button>
            ))}
          </div>
        )}

        {/* Input bar */}
        <div style={{ borderTop: '1px solid var(--border)', padding: '14px 20px', display: 'flex', gap: 10, alignItems: 'center' }}>
          <span style={{ fontSize: 11, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', flexShrink: 0, userSelect: 'none' }}>📎</span>
          <input
            id="chat-input"
            className="form-input"
            style={{ flex: 1 }}
            placeholder="AI Coachdan so'rash..."
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && !e.shiftKey && sendMessage()}
            disabled={loading}
          />
          <button
            id="send-btn"
            className="btn btn-primary"
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            style={{ padding: '11px 14px', flexShrink: 0 }}
          >
            <Send size={15} />
          </button>
        </div>

        <div style={{ padding: '4px 20px 10px', display: 'flex', justifyContent: 'space-between' }}>
          <span style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>Model: BankAI-Core-v2</span>
          <span style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>Javoblar hujjatlar bazasiga asoslangan</span>
        </div>
      </div>

      {/* ── Right Panel ── */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        {/* Documents */}
        <div className="glass" style={{ padding: 18 }}>
          <h3 style={{ fontSize: 14, fontWeight: 700, color: 'var(--on-surface)', marginBottom: 14 }}>
            O'rganilayotgan hujjatlar
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {RAG_DOCS.map((doc, i) => (
              <div key={i} style={{
                padding: '10px 12px',
                borderRadius: 10,
                background: doc.indexed ? 'rgba(37,99,235,0.08)' : 'var(--glass-1-bg)',
                border: `1px solid ${doc.indexed ? 'rgba(37,99,235,0.25)' : 'var(--border)'}`,
                display: 'flex', alignItems: 'center', gap: 10,
              }}>
                <FileText size={14} color={doc.indexed ? 'var(--primary-light)' : 'var(--text-muted)'} style={{ flexShrink: 0 }} />
                <div style={{ flex: 1, overflow: 'hidden' }}>
                  <p style={{ fontSize: 12, fontWeight: 500, color: 'var(--on-surface)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{doc.name}</p>
                  <p style={{ fontSize: 10, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', marginTop: 1 }}>
                    {doc.size}
                    {doc.indexed && <span style={{ color: 'var(--success)', marginLeft: 6 }}>● Indexed</span>}
                  </p>
                </div>
              </div>
            ))}
          </div>
          <button className="btn btn-secondary btn-sm btn-full" style={{ marginTop: 12 }}>
            <Plus size={12} /> Yangi hujjat qo'shish
          </button>
        </div>

        {/* RAG Metrics */}
        <div className="glass" style={{ padding: 18 }}>
          <h3 style={{ fontSize: 14, fontWeight: 700, color: 'var(--on-surface)', marginBottom: 14 }}>RAG Metrikalari</h3>
          {[
            { label: 'Aniqlik darajasi',  value: 98, color: 'var(--success)' },
            { label: 'Kontekst qamrovi', value: 85, color: 'var(--primary)' },
          ].map((m, i) => (
            <div key={i} style={{ marginBottom: i === 0 ? 12 : 0 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 5 }}>
                <span style={{ fontSize: 12, color: 'var(--on-surface-variant)' }}>{m.label}</span>
                <span style={{ fontSize: 12, fontWeight: 700, color: m.color, fontFamily: 'var(--font-mono)' }}>{m.value}%</span>
              </div>
              <div className="progress-bar" style={{ height: 5 }}>
                <div style={{ height: 5, width: `${m.value}%`, borderRadius: '999px', background: m.color, transition: 'width 0.6s ease' }} />
              </div>
            </div>
          ))}
          <p style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 14, lineHeight: 1.5 }}>
            Tizim hozirda faqat tasdiqlangan ichki hujjatlar bazasidan ma'lumot olmoqda. Tashqi internet manbalariga ulanish o'chirilgan.
          </p>
        </div>
      </div>
    </div>
  )
}
