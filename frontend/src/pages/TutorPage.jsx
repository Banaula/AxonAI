import { useState, useRef, useEffect } from 'react'
import { useSearchParams, useNavigate } from 'react-router-dom'
import { sendMessage, uploadPdf } from '../api/tutor'
import { completeItem } from '../api/schedule'
import { useLayout } from '../context/LayoutContext'
import { useAuth } from '../context/AuthContext'

const STARTER_PROMPTS = [
  'Explain Virtual Memory & TLB with an analogy',
  'Why are B+ Trees used in DBMS indexing?',
  'Teach me Python decorators step-by-step'
]

export default function TutorPage() {
  const [searchParams] = useSearchParams()
  const initialTopicId = searchParams.get('topic_id') ? Number(searchParams.get('topic_id')) : null
  const scheduleId = searchParams.get('schedule_id') ? Number(searchParams.get('schedule_id')) : null
  const promptParam = searchParams.get('prompt')
  const documentParam = searchParams.get('document')
  const navigate = useNavigate()
  const { theme, toggleTheme } = useLayout()
  const { user } = useAuth()

  const [topicId] = useState(initialTopicId)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [copiedCodeId, setCopiedCodeId] = useState(null)
  const [currentMode, setCurrentMode] = useState(() => localStorage.getItem('axonai_coach_depth') || 'reasoning')

  // Load chat sessions from localStorage (starts clean with real user conversations)
  const [sessions, setSessions] = useState(() => {
    try {
      const saved = localStorage.getItem('axonai_tutor_sessions')
      if (saved) {
        const parsed = JSON.parse(saved)
        if (Array.isArray(parsed)) return parsed
      }
    } catch {}
    return []
  })

  // Current active session ID
  const [activeSessionId, setActiveSessionId] = useState(() => {
    if (promptParam || documentParam) {
      return `sess_${Date.now()}`
    }
    try {
      const saved = localStorage.getItem('axonai_active_session_id')
      if (saved) return saved
    } catch {}
    return `sess_${Date.now()}`
  })

  // Messages in active session (fresh start when launched for a specific prompt or PDF)
  const [messages, setMessages] = useState(() => {
    if (promptParam || documentParam) return []
    try {
      const saved = sessionStorage.getItem('axonai_chat_history')
      if (saved) return JSON.parse(saved)
    } catch {}
    return []
  })

  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [activeDocument, setActiveDocument] = useState(null)
  const [uploadingPdf, setUploadingPdf] = useState(false)
  const bottomRef = useRef(null)
  const inputRef = useRef(null)
  const fileInputRef = useRef(null)
  const initialSentRef = useRef(false)

  const handlePdfUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      alert('Please select a valid PDF file.')
      return
    }
    setUploadingPdf(true)
    try {
      const res = await uploadPdf(file)
      const docInfo = {
        filename: res.data.filename,
        chunks_count: res.data.chunks_count,
        pages_count: res.data.pages_count,
      }
      setActiveDocument(docInfo)
      const announcementMsg = {
        role: 'assistant',
        content: `📑 **Lecture Notes Uploaded & Grounded!**\n\nI have indexed **${res.data.filename}** (${res.data.chunks_count} semantic chunks across ${res.data.pages_count} pages) into Pinecone for your learning session.\n\nAsk any question, and I will cite answers directly from your uploaded slides!`,
        path: 'uploaded_pdf',
        citations: [
          {
            source_type: 'uploaded_pdf',
            source_url_or_filename: `${res.data.filename} (Page 1)`,
            label: `📄 Your Notes: ${res.data.filename}`,
            text_snippet: `Indexed ${res.data.chunks_count} knowledge chunks.`
          }
        ]
      }
      setMessages(prev => [...prev, announcementMsg])
    } catch (err) {
      console.error('PDF upload error:', err)
      const errMsg = err.response?.data?.detail || 'Failed to upload and index PDF notes.'
      alert(`Upload Failed: ${errMsg}`)
    } finally {
      setUploadingPdf(false)
      if (fileInputRef.current) fileInputRef.current.value = ''
    }
  }

  const handleClearDocument = () => {
    setActiveDocument(null)
  }

  // Persist sessions & active ID
  useEffect(() => {
    try {
      localStorage.setItem('axonai_tutor_sessions', JSON.stringify(sessions))
      localStorage.setItem('axonai_active_session_id', activeSessionId)
    } catch {}
  }, [sessions, activeSessionId])

  // Persist active messages
  useEffect(() => {
    try {
      sessionStorage.setItem('axonai_chat_history', JSON.stringify(messages))
    } catch {}
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const handleSelectSession = (session) => {
    setActiveSessionId(session.id)
    setCurrentMode(session.mode || 'overview')
    if (session.messages && session.messages.length > 0) {
      setMessages(session.messages)
    } else {
      // Start with that topic prompt
      setMessages([])
      handleSend(session.title, session.mode || 'overview')
    }
  }

  const handleNewChat = () => {
    const newId = `sess_${Date.now()}`
    setActiveSessionId(newId)
    setMessages([])
    setInput('')
    setCurrentMode('overview')
    sessionStorage.removeItem('axonai_chat_history')
    inputRef.current?.focus()
  }

  const handleDeleteSession = (e, idToDelete) => {
    e.stopPropagation()
    const updated = sessions.filter(s => s.id !== idToDelete)
    setSessions(updated)
    if (activeSessionId === idToDelete) {
      handleNewChat()
    }
  }

  const handleSend = async (queryText, modeOverride) => {
    const q = (queryText || input).trim()
    if (!q || loading) return
    const modeToSend = modeOverride || currentMode

    setInput('')
    const userMsg = { role: 'user', content: q, mode: modeToSend }
    const nextMessages = [...messages, userMsg]
    setMessages(nextMessages)
    setLoading(true)

    // Update session in history, preserving original title after first message
    setSessions(prev => {
      const exists = prev.find(s => s.id === activeSessionId)
      if (exists) {
        return prev.map(s => s.id === activeSessionId ? { ...s, title: s.title || q.slice(0, 36), mode: modeToSend, messages: nextMessages } : s)
      } else {
        return [{ id: activeSessionId, title: q.slice(0, 36), mode: modeToSend, messages: nextMessages }, ...prev]
      }
    })

    try {
      const res = await sendMessage(q, topicId, modeToSend, activeDocument?.filename || documentParam)
      const data = res.data || {}
      const answer = data.answer || "No response received."
      const effectivePath = data.source_path || data.retrieval_path || 'web_fallback'
      const citations = data.citations || []
      const isWeb = effectivePath === 'web_fallback'

      const assistantMsg = {
        role: 'assistant',
        content: answer,
        path: effectivePath,
        citations,
        isWeb,
        similarity: data.similarity_score,
      }

      setMessages(m => {
        const full = [...m, assistantMsg]
        // update session in list
        setSessions(sPrev => sPrev.map(s => s.id === activeSessionId ? { ...s, messages: full } : s))
        return full
      })
    } catch (err) {
      console.error("Tutor chat error:", err)
      const isAuthError = err.response?.status === 401
      const isTimeout = err.code === 'ECONNABORTED' || err.message?.includes('timeout')
      const isNetworkError = !err.response && !isTimeout
      let errorMsg
      if (isAuthError) {
        errorMsg = "Your session has expired. Please refresh the page or log in again."
      } else if (isTimeout) {
        errorMsg = "Request timed out while formulating response. Please retry your question."
      } else if (isNetworkError) {
        errorMsg = "Cannot connect to backend server. Please verify that the backend is active on port 8000."
      } else {
        errorMsg = err.response?.data?.detail || 'Inference engine is temporarily busy. Please retry your query.'
      }
      setMessages(m => [...m, {
        role: 'assistant',
        content: `⚠️ ${typeof errorMsg === 'string' ? errorMsg : JSON.stringify(errorMsg)}`,
        path: 'error'
      }])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (documentParam) {
      setActiveDocument({
        filename: documentParam,
        chunks_count: 0,
        pages_count: 0
      })
      if (!promptParam && messages.length === 0) {
        setMessages([
          {
            role: 'assistant',
            content: `📑 **Focused Document Study Session Activated!**\n\nI have loaded your uploaded notes: **${documentParam}**.\n\nAll my explanations will now be strictly grounded in your document with page citations. What concept or problem from your notes should we explore first?`,
            path: 'uploaded_pdf',
            citations: [
              {
                source_type: 'uploaded_pdf',
                source_url_or_filename: `${documentParam} (Page 1)`,
                label: `📄 Your Notes: ${documentParam}`
              }
            ]
          }
        ])
      }
    }
  }, [documentParam])

  useEffect(() => {
    if (promptParam && !initialSentRef.current) {
      initialSentRef.current = true
      handleSend(promptParam)
    }
  }, [promptParam])

  const handleMarkDone = async () => {
    if (scheduleId) await completeItem(scheduleId).catch(() => {})
    navigate('/schedule')
  }

  const copyToClipboard = (text, id) => {
    navigator.clipboard.writeText(text)
    setCopiedCodeId(id)
    setTimeout(() => setCopiedCodeId(null), 2000)
  }

  // Markdown Formatter
  const renderFormattedContent = (content) => {
    const parts = content.split(/(```[\s\S]*?```)/g)
    return parts.map((part, pIdx) => {
      if (part.startsWith('```') && part.endsWith('```')) {
        const lines = part.slice(3, -3).trim().split('\n')
        const lang = lines[0].match(/^[a-zA-Z0-9_-]+$/) ? lines[0] : 'code'
        const codeText = lang === lines[0] ? lines.slice(1).join('\n') : lines.join('\n')
        const codeBlockId = `code_${pIdx}`

        return (
          <div key={pIdx} style={{ margin: '1rem 0', borderRadius: '10px', overflow: 'hidden', border: '1px solid var(--border-card)', background: 'var(--bg-code)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.45rem 1rem', background: 'rgba(255, 255, 255, 0.04)', borderBottom: '1px solid rgba(255, 255, 255, 0.08)', fontSize: '0.75rem', color: '#94a3b8' }}>
              <span style={{ textTransform: 'uppercase', fontFamily: 'var(--font-mono)', fontWeight: 600, color: '#93c5fd' }}>{lang}</span>
              <button
                onClick={() => copyToClipboard(codeText, codeBlockId)}
                style={{ background: 'transparent', border: 'none', color: copiedCodeId === codeBlockId ? '#34d399' : '#818cf8', cursor: 'pointer', fontSize: '0.75rem', fontWeight: 500 }}
              >
                {copiedCodeId === codeBlockId ? '✓ Copied' : 'Copy'}
              </button>
            </div>
            <pre style={{ margin: 0, padding: '1.1rem', overflowX: 'auto', fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: '#e2e8f0', lineHeight: '1.6' }}>
              <code>{codeText}</code>
            </pre>
          </div>
        )
      }

      const paragraphs = part.split('\n\n')
      return (
        <div key={pIdx}>
          {paragraphs.map((para, paraIdx) => {
            const clean = para.trim()
            if (!clean) return null

            if (clean.startsWith('### ')) {
              return (
                <h4 key={paraIdx} style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-main)', margin: '1rem 0 0.35rem 0', letterSpacing: '-0.01em' }}>
                  {clean.replace('### ', '')}
                </h4>
              )
            }
            if (clean.startsWith('## ')) {
              return (
                <h3 key={paraIdx} style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-accent)', margin: '1.15rem 0 0.4rem 0' }}>
                  {clean.replace('## ', '')}
                </h3>
              )
            }

            if (clean.startsWith('- ') || clean.startsWith('* ')) {
              const items = clean.split('\n').filter(l => l.trim())
              return (
                <ul key={paraIdx} style={{ margin: '0.5rem 0', paddingLeft: '1.25rem', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                  {items.map((it, itemIdx) => (
                    <li key={itemIdx} style={{ lineHeight: '1.65', color: 'var(--text-main)', fontSize: '0.925rem' }}>
                      {formatInline(it.replace(/^[-*]\s+/, ''))}
                    </li>
                  ))}
                </ul>
              )
            }

            if (/^\d+\.\s/.test(clean)) {
              const items = clean.split('\n').filter(l => l.trim())
              return (
                <ol key={paraIdx} style={{ margin: '0.5rem 0', paddingLeft: '1.25rem', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                  {items.map((it, itemIdx) => (
                    <li key={itemIdx} style={{ lineHeight: '1.65', color: 'var(--text-main)', fontSize: '0.925rem' }}>
                      {formatInline(it.replace(/^\d+\.\s+/, ''))}
                    </li>
                  ))}
                </ol>
              )
            }

            return (
              <p key={paraIdx} style={{ margin: '0.5rem 0', lineHeight: '1.65', color: 'var(--text-main)', fontSize: '0.925rem' }}>
                {formatInline(clean)}
              </p>
            )
          })}
        </div>
      )
    })
  }

  const formatInline = (text) => {
    const parts = text.split(/(\*\*.*?\*\*|`.*?`)/g)
    return parts.map((part, idx) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={idx} style={{ color: 'var(--text-main)', fontWeight: 700 }}>{part.slice(2, -2)}</strong>
      }
      if (part.startsWith('`') && part.endsWith('`')) {
        return (
          <code key={idx} style={{ background: 'rgba(99, 102, 241, 0.12)', border: '1px solid rgba(99, 102, 241, 0.25)', borderRadius: '4px', padding: '0.1rem 0.3rem', fontFamily: 'var(--font-mono)', fontSize: '0.85em', color: 'var(--text-accent)' }}>
            {part.slice(1, -1)}
          </code>
        )
      }
      return part
    })
  }

  return (
    <div style={{ display: 'flex', width: '100vw', height: '100vh', overflow: 'hidden', background: 'var(--bg-canvas)' }}>
      
      {/* 1. Left Chat History Sidebar */}
      <aside
        style={{
          width: sidebarOpen ? '245px' : '0px',
          minWidth: sidebarOpen ? '245px' : '0px',
          background: 'var(--bg-sidebar)',
          borderRight: sidebarOpen ? '1px solid var(--border-subtle)' : 'none',
          display: 'flex',
          flexDirection: 'column',
          transition: 'all 0.25s cubic-bezier(0.16, 1, 0.3, 1)',
          overflow: 'hidden',
          position: 'relative',
          zIndex: 40
        }}
      >
        {sidebarOpen && (
          <>
            <div style={{ padding: '0.9rem 0.85rem 0.65rem 0.85rem' }}>
              <button
                onClick={handleNewChat}
                className="btn-primary btn-sm"
                style={{ width: '100%', padding: '0.6rem 1rem', borderRadius: '10px' }}
              >
                <span>+ New Chat</span>
              </button>

              <button
                onClick={() => navigate('/documents')}
                className="btn-secondary btn-sm"
                style={{ width: '100%', marginTop: '0.5rem', padding: '0.5rem 0.85rem', borderRadius: '10px', fontSize: '0.8rem' }}
              >
                📄 PDF Notes Library
              </button>
            </div>

            <div style={{ flex: 1, overflowY: 'auto', padding: '0.5rem 0.65rem', display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
              {sessions.length === 0 ? (
                <div style={{ fontSize: '0.78rem', color: 'var(--text-subtle)', padding: '1rem 0.5rem', textAlign: 'center' }}>
                  Your past chats will appear here.
                </div>
              ) : sessions.map(s => {
                const isActive = activeSessionId === s.id
                return (
                  <div
                    key={s.id}
                    onClick={() => handleSelectSession(s)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '0.5rem 0.7rem',
                      borderRadius: '8px',
                      cursor: 'pointer',
                      fontSize: '0.825rem',
                      color: isActive ? 'var(--nav-active-text)' : 'var(--text-muted)',
                      background: isActive ? 'rgba(99, 102, 241, 0.14)' : 'transparent',
                      border: isActive ? '1px solid rgba(99, 102, 241, 0.3)' : '1px solid transparent'
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem', overflow: 'hidden' }}>
                      <span style={{ fontSize: '0.85rem' }}>💬</span>
                      <span style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                        {s.title}
                      </span>
                    </div>

                    <button
                      onClick={(e) => handleDeleteSession(e, s.id)}
                      title="Delete chat"
                      style={{
                        background: 'transparent',
                        border: 'none',
                        color: 'var(--text-subtle)',
                        cursor: 'pointer',
                        padding: '0.15rem',
                        fontSize: '0.75rem'
                      }}
                    >
                      ✕
                    </button>
                  </div>
                )
              })}
            </div>

            <div style={{ padding: '0.75rem 1rem', borderTop: '1px solid var(--border-subtle)', background: 'var(--bg-sidebar)' }}>
              <button
                onClick={() => navigate('/dashboard')}
                style={{
                  background: 'transparent',
                  border: 'none',
                  color: 'var(--text-muted)',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.45rem',
                  fontSize: '0.85rem',
                  fontWeight: 600,
                  width: '100%',
                  padding: '0.3rem 0'
                }}
              >
                <span>← Back to Dashboard</span>
              </button>
            </div>
          </>
        )}
      </aside>

      {/* 2. Main Tutor Area */}
      <main style={{ flex: 1, display: 'flex', flexDirection: 'column', height: '100vh', overflow: 'hidden', position: 'relative' }}>
        
        {/* Clean Minimal Header */}
        <header
          style={{
            height: '52px',
            borderBottom: '1px solid var(--border-subtle)',
            background: 'var(--bg-topbar)',
            backdropFilter: 'blur(12px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '0 1.25rem',
            zIndex: 30
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <button
              onClick={() => setSidebarOpen(o => !o)}
              title={sidebarOpen ? 'Hide Sidebar' : 'Show Sidebar'}
              style={{
                background: 'transparent',
                border: 'none',
                color: 'var(--text-muted)',
                fontSize: '1.1rem',
                cursor: 'pointer',
                padding: '0.3rem',
                borderRadius: '6px'
              }}
            >
              ☰
            </button>

            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontSize: '0.95rem' }}>
              <span style={{ fontWeight: 800, color: 'var(--text-accent)' }}>AxonAI</span>
              <span style={{ color: 'var(--border-card)' }}>|</span>
              <span style={{ color: 'var(--text-muted)', fontWeight: 600 }}>AI Coach</span>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <button
              onClick={() => navigate('/documents')}
              className="btn-secondary btn-sm"
              style={{ fontSize: '0.75rem', padding: '0.3rem 0.7rem', borderRadius: '999px' }}
            >
              📄 PDF Notes
            </button>
            {scheduleId && (
              <button
                className="btn-primary btn-sm"
                onClick={handleMarkDone}
                style={{ fontSize: '0.75rem', padding: '0.3rem 0.75rem', borderRadius: '999px' }}
              >
                Mark Milestone Done ✓
              </button>
            )}
            <button
              onClick={toggleTheme}
              title={theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
              style={{
                background: 'var(--bg-surface)',
                border: '1px solid var(--border-card)',
                color: 'var(--text-main)',
                borderRadius: '999px',
                padding: '0.28rem 0.65rem',
                cursor: 'pointer',
                fontSize: '0.75rem',
                fontWeight: 600
              }}
            >
              {theme === 'dark' ? '☀️ Light' : '🌙 Dark'}
            </button>
          </div>
        </header>

        {/* Conversation Viewport */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '1rem', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div style={{ width: '100%', maxWidth: '820px', display: 'flex', flexDirection: 'column', gap: '1.35rem', minHeight: '100%' }}>
            
            {messages.length === 0 && (
              <div style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: '1.5rem 0.5rem' }}>
                <div
                  style={{
                    width: '54px',
                    height: '54px',
                    borderRadius: '14px',
                    background: 'linear-gradient(135deg, #6366f1 0%, #06b6d4 100%)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '1.5rem',
                    color: '#ffffff',
                    marginBottom: '0.9rem'
                  }}
                >
                  ✦
                </div>

                <h1 style={{ fontSize: '1.65rem', fontWeight: 800, color: 'var(--text-main)', marginBottom: '0.3rem' }}>
                  Hello, {user?.name || 'Learner'}
                </h1>
                <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)', marginBottom: '1.75rem' }}>
                  Choose a coaching depth or ask any question below.
                </p>

                {/* 3 Clean Mode Cards */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))', gap: '0.85rem', width: '100%', maxWidth: '720px', marginBottom: '1.5rem' }}>
                  {[
                    { id: 'overview', color: '#10b981', title: 'Overview', desc: 'Quick summary & mental model' },
                    { id: 'reasoning', color: '#3b82f6', title: 'Reasoning', desc: 'Step-by-step guided breakdown' },
                    { id: 'deep_dive', color: '#8b5cf6', title: 'Deep Dive', desc: 'Full technical mechanics & code' }
                  ].map(m => {
                    const active = currentMode === m.id
                    return (
                      <div
                        key={m.id}
                        onClick={() => setCurrentMode(m.id)}
                        style={{
                          padding: '1rem 1.15rem',
                          borderRadius: '12px',
                          background: 'var(--bg-surface)',
                          border: active ? `1.5px solid ${m.color}` : '1px solid var(--border-card)',
                          cursor: 'pointer',
                          textAlign: 'left',
                          boxShadow: active ? `0 0 0 2px ${m.color}33` : 'var(--shadow-card)'
                        }}
                      >
                        <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: m.color, marginBottom: '0.6rem' }} />
                        <div style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.25rem' }}>{m.title}</div>
                        <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>{m.desc}</div>
                      </div>
                    )
                  })}
                </div>

                {/* Quick Starter Prompts */}
                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', justifyContent: 'center' }}>
                  {STARTER_PROMPTS.map((sp, idx) => (
                    <button
                      key={idx}
                      onClick={() => handleSend(sp)}
                      className="quick-prompt-pill"
                    >
                      💡 {sp}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Active Messages List */}
            {messages.map((msg, i) => {
              const isUser = msg.role === 'user'

              return (
                <div
                  key={i}
                  style={{
                    display: 'flex',
                    gap: '0.85rem',
                    alignItems: 'flex-start',
                    justifyContent: isUser ? 'flex-end' : 'flex-start',
                    width: '100%'
                  }}
                >
                  {!isUser && (
                    <div
                      style={{
                        width: '32px',
                        height: '32px',
                        borderRadius: '8px',
                        background: 'linear-gradient(135deg, #2563eb 0%, #8b5cf6 100%)',
                        color: '#ffffff',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '0.95rem',
                        flexShrink: 0,
                        marginTop: '0.2rem'
                      }}
                    >
                      ⚡
                    </div>
                  )}

                  <div
                    style={{
                      maxWidth: isUser ? '75%' : '100%',
                      flex: isUser ? 'none' : '1',
                      background: isUser ? 'var(--primary)' : 'transparent',
                      borderRadius: isUser ? '16px 16px 4px 16px' : '0',
                      padding: isUser ? '0.75rem 1.1rem' : '0.2rem 0',
                      color: isUser ? '#ffffff' : 'var(--text-main)'
                    }}
                  >
                    <div style={{ lineHeight: '1.65', fontSize: '0.925rem' }}>
                      {isUser ? (
                        <div style={{ whiteSpace: 'pre-wrap', color: '#ffffff' }}>{msg.content}</div>
                      ) : (
                        renderFormattedContent(msg.content)
                      )}
                    </div>

                    {!isUser && msg.citations && msg.citations.length > 0 && (
                      <div style={{ marginTop: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.45rem', flexWrap: 'wrap' }}>
                        <span style={{ fontSize: '0.72rem', color: 'var(--text-subtle)' }}>Sources:</span>
                        {msg.citations.map((c, ci) => {
                          const isUploaded = c.source_type === 'uploaded_pdf'
                          return (
                            <span
                              key={ci}
                              style={{
                                fontSize: '0.72rem',
                                color: isUploaded ? 'var(--text-emerald)' : 'var(--text-cyan)',
                                background: 'var(--bg-surface-elevated)',
                                border: '1px solid var(--border-subtle)',
                                borderRadius: '4px',
                                padding: '0.15rem 0.5rem',
                                fontWeight: 600
                              }}
                              title={c.text_snippet || c.source_url_or_filename}
                            >
                              {isUploaded ? '📄 ' : ''}{c.label || c.source_url_or_filename}
                            </span>
                          )
                        })}
                      </div>
                    )}
                  </div>
                </div>
              )
            })}

            {loading && (
              <div style={{ display: 'flex', gap: '0.85rem', alignItems: 'center', padding: '0.5rem 0' }}>
                <div
                  style={{
                    width: '32px',
                    height: '32px',
                    borderRadius: '8px',
                    background: 'linear-gradient(135deg, #2563eb 0%, #8b5cf6 100%)',
                    color: '#ffffff',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '0.95rem'
                  }}
                >
                  ⚡
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                  <span className="status-pulse-dot" />
                  <span>Thinking...</span>
                </div>
              </div>
            )}

            <div ref={bottomRef} />
          </div>
        </div>

        {/* Bottom Input Area */}
        <div style={{ padding: '0.5rem 1.25rem 1rem 1.25rem', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div style={{ width: '100%', maxWidth: '820px', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.55rem' }}>
            <input
              type="file"
              ref={fileInputRef}
              accept=".pdf"
              onChange={handlePdfUpload}
              style={{ display: 'none' }}
            />

            {activeDocument && (
              <div style={{
                width: '100%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                background: 'var(--bg-surface-elevated)',
                border: '1px solid var(--primary)',
                borderRadius: '9999px',
                padding: '0.35rem 0.9rem',
                fontSize: '0.8rem',
                color: 'var(--text-main)'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', overflow: 'hidden' }}>
                  <span>📄</span>
                  <span style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    <strong>Active PDF:</strong> {activeDocument.filename}
                  </span>
                </div>
                <button
                  type="button"
                  onClick={handleClearDocument}
                  style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)', cursor: 'pointer', fontSize: '0.8rem' }}
                >
                  ✕ Unlink
                </button>
              </div>
            )}

            <form
              onSubmit={(e) => {
                e.preventDefault()
                handleSend()
              }}
              style={{
                width: '100%',
                background: 'var(--bg-surface)',
                border: activeDocument ? '1.5px solid var(--primary)' : '1px solid var(--border-card)',
                borderRadius: '9999px',
                padding: '0.4rem 0.55rem 0.4rem 0.85rem',
                display: 'flex',
                alignItems: 'center',
                gap: '0.6rem',
                boxShadow: 'var(--shadow-card)'
              }}
            >
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={uploadingPdf}
                title="Upload Lecture PDF"
                style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '50%',
                  background: 'var(--bg-surface-elevated)',
                  border: '1px solid var(--border-subtle)',
                  color: 'var(--text-muted)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: uploadingPdf ? 'wait' : 'pointer',
                  fontSize: '0.95rem',
                  flexShrink: 0
                }}
              >
                {uploadingPdf ? '⏳' : '📎'}
              </button>

              <input
                ref={inputRef}
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder={
                  uploadingPdf
                    ? 'Processing PDF...'
                    : activeDocument
                      ? `Ask about ${activeDocument.filename}...`
                      : 'Ask any question or concept...'
                }
                disabled={loading || uploadingPdf}
                style={{
                  flex: 1,
                  background: 'transparent',
                  border: 'none',
                  outline: 'none',
                  color: 'var(--text-main)',
                  fontSize: '0.925rem',
                  padding: '0.35rem 0'
                }}
              />

              <button
                type="submit"
                disabled={loading || uploadingPdf || !input.trim()}
                style={{
                  width: '36px',
                  height: '36px',
                  borderRadius: '50%',
                  background: input.trim() && !loading && !uploadingPdf ? 'var(--primary)' : 'var(--bg-surface-elevated)',
                  border: 'none',
                  color: input.trim() && !loading && !uploadingPdf ? '#ffffff' : 'var(--text-subtle)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: input.trim() && !loading && !uploadingPdf ? 'pointer' : 'default',
                  fontSize: '1rem',
                  flexShrink: 0
                }}
                title="Send"
              >
                ➤
              </button>
            </form>

            {/* Compact Mode Pills */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              {[
                { id: 'overview', label: 'Overview', color: '#10b981' },
                { id: 'reasoning', label: 'Reasoning', color: '#3b82f6' },
                { id: 'deep_dive', label: 'Deep Dive', color: '#8b5cf6' }
              ].map(m => (
                <button
                  key={m.id}
                  type="button"
                  onClick={() => setCurrentMode(m.id)}
                  style={{
                    background: currentMode === m.id ? `${m.color}20` : 'transparent',
                    border: currentMode === m.id ? `1px solid ${m.color}` : '1px solid var(--border-subtle)',
                    color: currentMode === m.id ? m.color : 'var(--text-subtle)',
                    fontSize: '0.68rem',
                    fontWeight: 700,
                    textTransform: 'uppercase',
                    padding: '0.18rem 0.6rem',
                    borderRadius: '999px',
                    cursor: 'pointer'
                  }}
                >
                  {m.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
