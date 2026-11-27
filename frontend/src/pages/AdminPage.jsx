import { useEffect, useState } from 'react'
import { getIngestionStatus, getQuestionsQueue, verifyQuestion, getRetrievalLogs } from '../api/admin'
import LoadingSpinner from '../components/LoadingSpinner'

export default function AdminPage() {
  const [activeTab, setActiveTab] = useState('verification') // 'verification' | 'ingestion' | 'telemetry'
  const [statusData, setStatusData] = useState(null)
  const [queueData, setQueueData] = useState(null)
  const [logsData, setLogsData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [verifyingId, setVerifyingId] = useState(null)
  const [actionNotice, setActionNotice] = useState(null)

  const loadData = () => {
    setLoading(true)
    Promise.all([
      getIngestionStatus().catch(() => ({ data: null })),
      getQuestionsQueue().catch(() => ({ data: null })),
      getRetrievalLogs().catch(() => ({ data: null }))
    ])
      .then(([sRes, qRes, lRes]) => {
        setStatusData(sRes.data)
        setQueueData(qRes.data)
        setLogsData(lRes.data)
      })
      .catch(err => console.error("Admin load error:", err))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    loadData()
  }, [])

  const handleVerify = async (questionId) => {
    setVerifyingId(questionId)
    try {
      await verifyQuestion(questionId, { is_verified: true })
      setActionNotice(`Question #${questionId} approved and marked verified!`)
      setTimeout(() => setActionNotice(null), 3000)
      // Remove verified question from local list
      if (queueData?.questions) {
        setQueueData({
          ...queueData,
          total_queued: queueData.total_queued - 1,
          questions: queueData.questions.filter(q => q.id !== questionId)
        })
      }
    } catch (err) {
      console.error("Failed to verify question:", err)
      alert("Failed to verify question. Check backend logs.")
    } finally {
      setVerifyingId(null)
    }
  }

  if (loading) return <LoadingSpinner label="Loading Admin Intelligence & Verification Console..." />

  return (
    <div className="dashboard-wrapper">
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <div className="section-step-tag">ADMIN & CURATOR CONSOLE</div>
          <h1 style={{ fontSize: '2.1rem', fontWeight: 800, color: '#ffffff', letterSpacing: '-0.02em', marginBottom: '0.4rem' }}>
            Curriculum Ingestion & Verification Queue
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem' }}>
            Review LLM-generated MCQs, monitor Pinecone 1536-dim vector store status, and audit RAG retrieval paths.
          </p>
        </div>

        {actionNotice && (
          <div style={{ padding: '0.65rem 1.25rem', background: 'rgba(16, 185, 129, 0.15)', border: '1px solid #10b981', borderRadius: '12px', color: '#6ee7b7', fontSize: '0.875rem', fontWeight: 600 }}>
            ✓ {actionNotice}
          </div>
        )}
      </div>

      {/* Admin Tabs */}
      <div style={{ display: 'flex', gap: '0.65rem', marginBottom: '2rem', flexWrap: 'wrap' }}>
        <button
          onClick={() => setActiveTab('verification')}
          style={{
            padding: '0.65rem 1.25rem',
            borderRadius: '12px',
            background: activeTab === 'verification' ? 'var(--primary)' : 'var(--bg-surface)',
            color: activeTab === 'verification' ? '#ffffff' : 'var(--text-muted)',
            border: activeTab === 'verification' ? '1px solid #818cf8' : '1px solid var(--border-card)',
            fontWeight: 600,
            fontSize: '0.875rem',
            cursor: 'pointer'
          }}
        >
          <span>📋 Question Verification Queue ({queueData?.total_queued ?? 0})</span>
        </button>

        <button
          onClick={() => setActiveTab('ingestion')}
          style={{
            padding: '0.65rem 1.25rem',
            borderRadius: '12px',
            background: activeTab === 'ingestion' ? 'var(--primary)' : 'var(--bg-surface)',
            color: activeTab === 'ingestion' ? '#ffffff' : 'var(--text-muted)',
            border: activeTab === 'ingestion' ? '1px solid #818cf8' : '1px solid var(--border-card)',
            fontWeight: 600,
            fontSize: '0.875rem',
            cursor: 'pointer'
          }}
        >
          <span>📦 Ingestion & Vector Store Health</span>
        </button>

        <button
          onClick={() => setActiveTab('telemetry')}
          style={{
            padding: '0.65rem 1.25rem',
            borderRadius: '12px',
            background: activeTab === 'telemetry' ? 'var(--primary)' : 'var(--bg-surface)',
            color: activeTab === 'telemetry' ? '#ffffff' : 'var(--text-muted)',
            border: activeTab === 'telemetry' ? '1px solid #818cf8' : '1px solid var(--border-card)',
            fontWeight: 600,
            fontSize: '0.875rem',
            cursor: 'pointer'
          }}
        >
          <span>📡 RAG Audit Telemetry</span>
        </button>
      </div>

      {/* Tab 1: Question Verification Queue */}
      {activeTab === 'verification' && (
        <div>
          {(!queueData?.questions || queueData.questions.length === 0) ? (
            <div className="bento-card" style={{ textAlign: 'center', padding: '4rem 2rem' }}>
              <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🎉</div>
              <h3 style={{ color: 'var(--text-main)', marginBottom: '0.5rem', fontSize: '1.35rem' }}>All Questions Verified!</h3>
              <p style={{ color: 'var(--text-muted)', maxWidth: '460px', margin: '0 auto', fontSize: '0.9rem' }}>
                Every question in the curriculum database has been certified. To generate more questions, run the ingestion CLI: <code>python backend/scripts/generate_questions.py</code>.
              </p>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              {queueData.questions.map(q => (
                <div key={q.id} className="bento-card" style={{ padding: '1.75rem', borderLeft: '4px solid #f59e0b' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.85rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
                      <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: '#818cf8', fontWeight: 700 }}>
                        QUESTION #{q.id}
                      </span>
                      <span style={{ fontSize: '0.75rem', padding: '0.2rem 0.6rem', borderRadius: '6px', background: 'var(--bg-surface-elevated)', color: 'var(--text-muted)' }}>
                        {q.subject_name} • {q.topic_name}
                      </span>
                    </div>

                    <span style={{
                      fontSize: '0.72rem',
                      fontWeight: 700,
                      textTransform: 'uppercase',
                      padding: '0.2rem 0.65rem',
                      borderRadius: '999px',
                      background: q.difficulty === 'hard' ? 'rgba(239, 68, 68, 0.15)' : q.difficulty === 'medium' ? 'rgba(245, 158, 11, 0.15)' : 'rgba(16, 185, 129, 0.15)',
                      color: q.difficulty === 'hard' ? '#fca5a5' : q.difficulty === 'medium' ? '#fcd34d' : '#86efac',
                      border: '1px solid rgba(255, 255, 255, 0.1)'
                    }}>
                      {q.difficulty}
                    </span>
                  </div>

                  <p style={{ fontSize: '1.05rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '1.15rem' }}>
                    {q.text}
                  </p>

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '0.65rem', marginBottom: '1.35rem' }}>
                    {(q.options || []).map((opt, i) => {
                      const isCorrect = opt === q.correct_answer
                      return (
                        <div
                          key={i}
                          style={{
                            padding: '0.65rem 0.95rem',
                            borderRadius: '10px',
                            background: isCorrect ? 'rgba(16, 185, 129, 0.12)' : 'var(--bg-surface-elevated)',
                            border: isCorrect ? '1px solid #10b981' : '1px solid var(--border-subtle)',
                            color: isCorrect ? '#6ee7b7' : 'var(--text-muted)',
                            fontSize: '0.875rem',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.55rem'
                          }}
                        >
                          <span style={{ fontWeight: 700, opacity: 0.7 }}>{String.fromCharCode(65 + i)}.</span>
                          <span style={{ flex: 1 }}>{opt}</span>
                          {isCorrect && <span style={{ fontWeight: 800 }}>✓ Correct</span>}
                        </div>
                      )
                    })}
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingTop: '1rem', borderTop: '1px solid var(--border-subtle)' }}>
                    <span style={{ fontSize: '0.785rem', color: '#f59e0b', fontWeight: 600 }}>
                      ⚠️ Unverified (AI Generated from textbook chunks)
                    </span>

                    <button
                      className="btn-primary"
                      onClick={() => handleVerify(q.id)}
                      disabled={verifyingId === q.id}
                      style={{ padding: '0.55rem 1.25rem', fontSize: '0.85rem' }}
                    >
                      {verifyingId === q.id ? 'Approving...' : '✓ Approve & Verify Question'}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 2: Ingestion & Vector Store */}
      {activeTab === 'ingestion' && statusData && (
        <div>
          <div className="metrics-spacious-grid" style={{ marginBottom: '2rem' }}>
            <div className="metric-box">
              <div className="metric-box-header">
                <span className="metric-box-icon">📚</span>
                <span className="metric-box-title">Subjects & Topics</span>
              </div>
              <div className="metric-box-value">
                {statusData.curriculum?.subjects_count} <span className="metric-box-total">Subjects ({statusData.curriculum?.total_topics} Topics)</span>
              </div>
              <div className="metric-box-caption">
                All core disciplines and custom subjects active.
              </div>
            </div>

            <div className="metric-box">
              <div className="metric-box-header">
                <span className="metric-box-icon">🧠</span>
                <span className="metric-box-title">Pinecone Vector Index</span>
              </div>
              <div className="metric-box-value" style={{ color: '#818cf8' }}>
                {statusData.vector_store?.total_vector_count ?? 52} <span className="metric-box-total">Vectors</span>
              </div>
              <div className="metric-box-caption">
                Dimension: {statusData.vector_store?.dimension ?? 1536} • Model: Gemini Embedding
              </div>
            </div>

            <div className="metric-box">
              <div className="metric-box-header">
                <span className="metric-box-icon">✅</span>
                <span className="metric-box-title">MCQ Database</span>
              </div>
              <div className="metric-box-value" style={{ color: '#10b981' }}>
                {statusData.curriculum?.total_questions} <span className="metric-box-total">Total Questions</span>
              </div>
              <div className="metric-box-caption">
                {statusData.curriculum?.verified_questions} verified • {statusData.curriculum?.unverified_questions} in queue
              </div>
            </div>
          </div>

          <div className="bento-card">
            <div className="bento-card-header">
              <h3 className="bento-card-title">📄 Local Curriculum Textbooks in data/pdfs</h3>
              <span className="bento-card-badge">{statusData.indexed_documents?.length || 0} Files</span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              {(statusData.indexed_documents || []).map((doc, idx) => (
                <div
                  key={idx}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '0.85rem 1.15rem',
                    background: 'var(--bg-surface-elevated)',
                    borderRadius: '12px',
                    border: '1px solid var(--border-subtle)'
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <span style={{ fontSize: '1.25rem' }}>📄</span>
                    <div>
                      <div style={{ fontWeight: 600, color: 'var(--text-main)', fontSize: '0.9rem' }}>{doc.filename}</div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Verified University Syllabus Notes</div>
                    </div>
                  </div>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#818cf8' }}>
                    {doc.size_kb} KB
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Tab 3: RAG Audit Telemetry */}
      {activeTab === 'telemetry' && logsData && (
        <div className="bento-card">
          <div className="bento-card-header">
            <h3 className="bento-card-title">📡 Live RAG Telemetry Audit Events</h3>
            <span className="bento-card-badge">Threshold: {logsData.threshold}</span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            {logsData.recent_audit_events.map((evt, idx) => (
              <div
                key={idx}
                style={{
                  padding: '1rem 1.25rem',
                  background: 'var(--bg-surface-elevated)',
                  borderRadius: '12px',
                  border: '1px solid var(--border-subtle)',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '0.85rem'
                }}
              >
                <div>
                  <div style={{ fontWeight: 600, color: 'var(--text-main)', fontSize: '0.95rem', marginBottom: '0.2rem' }}>
                    "{evt.query}"
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    Timestamp: {evt.timestamp} • Status: {evt.status}
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: evt.score >= 0.65 ? '#10b981' : '#818cf8', fontWeight: 700 }}>
                    Score: {evt.score.toFixed(4)}
                  </span>
                  <span style={{
                    fontSize: '0.75rem',
                    fontWeight: 700,
                    padding: '0.25rem 0.65rem',
                    borderRadius: '6px',
                    background: evt.path === 'KNOWLEDGE_BASE' ? 'rgba(99, 102, 241, 0.2)' : 'rgba(6, 182, 212, 0.2)',
                    color: evt.path === 'KNOWLEDGE_BASE' ? '#a5b4fc' : '#67e8f9'
                  }}>
                    {evt.path}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
