import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { resolveTopic } from '../api/curriculum'
import { enrollSubject } from '../api/schedule'

export default function TopicLaunchpadModal({ query, onClose }) {
  const [loading, setLoading] = useState(true)
  const [resolved, setResolved] = useState(null)
  const [error, setError] = useState(null)
  const [loadingStep, setLoadingStep] = useState(1)
  const [enrolling, setEnrolling] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    if (!query || !query.trim()) return

    setLoading(true)
    setError(null)
    setLoadingStep(1)

    const t1 = setTimeout(() => setLoadingStep(2), 1100)
    const t2 = setTimeout(() => setLoadingStep(3), 2400)

    resolveTopic(query.trim())
      .then(res => setResolved(res.data))
      .catch(err => setError(err.response?.data?.detail || 'Failed to analyze topic. Please try again.'))
      .finally(() => {
        clearTimeout(t1)
        clearTimeout(t2)
        setLoading(false)
      })

    return () => {
      clearTimeout(t1)
      clearTimeout(t2)
    }
  }, [query])

  const handleStartFullFlow = () => {
    if (!resolved) return
    onClose()
    navigate(`/diagnostic/${resolved.subject_id}`)
  }

  const handleEnrollDirectly = async () => {
    if (!resolved?.subject_id) return
    setEnrolling(true)
    try {
      await enrollSubject(resolved.subject_id)
      window.dispatchEvent(new Event('axonai-schedule-updated'))
      onClose()
      navigate(`/schedule?subject_id=${resolved.subject_id}`)
    } catch {
      onClose()
      navigate('/schedule')
    } finally {
      setEnrolling(false)
    }
  }

  const handleDirectChat = () => {
    if (!resolved) return
    onClose()
    navigate(`/tutor?prompt=${encodeURIComponent(resolved.topic_name)}`)
  }

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 200,
        background: 'rgba(0, 0, 0, 0.7)',
        backdropFilter: 'blur(6px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '1.25rem'
      }}
      onClick={onClose}
    >
      <div
        style={{
          background: 'var(--bg-modal)',
          border: '1px solid var(--border-card)',
          borderRadius: '18px',
          width: '100%',
          maxWidth: '620px',
          maxHeight: '90vh',
          overflowY: 'auto',
          padding: '1.75rem',
          boxShadow: 'var(--shadow-hover)',
          position: 'relative'
        }}
        onClick={e => e.stopPropagation()}
      >
        <button
          onClick={onClose}
          style={{
            position: 'absolute',
            top: '1rem',
            right: '1rem',
            background: 'var(--bg-pill)',
            border: 'none',
            color: 'var(--text-muted)',
            borderRadius: '50%',
            width: '32px',
            height: '32px',
            cursor: 'pointer',
            fontSize: '1rem'
          }}
        >
          ✕
        </button>

        {loading ? (
          <div style={{ padding: '2.5rem 1rem', textAlign: 'center' }}>
            <div style={{ fontSize: '2.5rem', marginBottom: '0.75rem' }}>⚡</div>
            <h3 style={{ fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.35rem' }}>
              Preparing Study Plan for &ldquo;{query}&rdquo;
            </h3>
            <div style={{
              display: 'inline-flex',
              flexDirection: 'column',
              gap: '0.45rem',
              textAlign: 'left',
              background: 'var(--bg-surface-elevated)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '12px',
              padding: '0.9rem 1.15rem',
              marginTop: '0.75rem',
              fontSize: '0.825rem'
            }}>
              <div style={{ color: loadingStep >= 1 ? 'var(--text-emerald)' : 'var(--text-subtle)' }}>
                {loadingStep > 1 ? '✓' : '●'} Checking knowledge base...
              </div>
              <div style={{ color: loadingStep >= 2 ? 'var(--text-emerald)' : 'var(--text-subtle)' }}>
                {loadingStep > 2 ? '✓' : '●'} Structuring prerequisites & outline...
              </div>
              <div style={{ color: loadingStep >= 3 ? 'var(--text-emerald)' : 'var(--text-subtle)' }}>
                ● Preparing baseline diagnostic quiz...
              </div>
            </div>
          </div>
        ) : error ? (
          <div style={{ padding: '2rem 1rem', textAlign: 'center' }}>
            <h3 style={{ fontSize: '1.15rem', color: 'var(--accent-rose)', fontWeight: 700 }}>Could Not Prepare Topic</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', margin: '0.5rem 0 1.25rem 0' }}>{error}</p>
            <button onClick={onClose} className="btn-secondary btn-sm">Close</button>
          </div>
        ) : resolved ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.15rem' }}>
            <div>
              <span style={{
                display: 'inline-block',
                padding: '0.18rem 0.6rem',
                background: resolved.status === 'existing' ? 'rgba(16, 185, 129, 0.14)' : 'rgba(99, 102, 241, 0.14)',
                borderRadius: '999px',
                color: resolved.status === 'existing' ? 'var(--text-emerald)' : 'var(--text-accent)',
                fontSize: '0.7rem',
                fontWeight: 700,
                textTransform: 'uppercase',
                marginBottom: '0.4rem'
              }}>
                {resolved.status === 'existing' ? '📚 Verified Curriculum' : '🌐 Custom AI Synthesized'}
              </span>
              <h2 style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--text-main)', margin: 0 }}>
                {resolved.topic_name}
              </h2>
              <div style={{ fontSize: '0.825rem', color: 'var(--text-cyan)', marginTop: '0.15rem', fontWeight: 600 }}>
                Subject: {resolved.subject_name}
              </div>
            </div>

            <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', lineHeight: '1.55', margin: 0 }}>
              {resolved.description}
            </p>

            {resolved.subtopics && resolved.subtopics.length > 0 && (
              <div>
                <span style={{ fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-accent)', textTransform: 'uppercase', display: 'block', marginBottom: '0.4rem' }}>
                  Included Modules ({resolved.subtopics.length})
                </span>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                  {resolved.subtopics.map((st, idx) => (
                    <div
                      key={idx}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.6rem',
                        background: 'var(--bg-surface-elevated)',
                        border: '1px solid var(--border-subtle)',
                        borderRadius: '8px',
                        padding: '0.45rem 0.75rem',
                        fontSize: '0.825rem',
                        color: 'var(--text-main)'
                      }}
                    >
                      <span style={{ fontWeight: 700, color: 'var(--text-accent)', fontSize: '0.75rem' }}>{idx + 1}.</span>
                      <span>{st}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Concise 4-Step Flow Preview */}
            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(4, 1fr)',
              gap: '0.45rem',
              textAlign: 'center',
              background: 'var(--bg-surface-elevated)',
              borderRadius: '10px',
              padding: '0.65rem',
              border: '1px solid var(--border-subtle)',
              fontSize: '0.72rem',
              color: 'var(--text-secondary)'
            }}>
              <div>🎯 1. Quiz</div>
              <div>🗺️ 2. Plan</div>
              <div>⚡ 3. Coach</div>
              <div>📝 4. Verify</div>
            </div>

            {/* CTAs */}
            <div style={{ display: 'flex', gap: '0.65rem', paddingTop: '0.35rem', flexWrap: 'wrap' }}>
              <button onClick={handleStartFullFlow} className="btn-primary" style={{ flex: 1, minWidth: '210px', fontSize: '0.85rem' }}>
                🎯 Start Baseline Quiz →
              </button>

              <button
                onClick={handleEnrollDirectly}
                disabled={enrolling}
                className="btn-secondary"
                style={{ fontSize: '0.825rem' }}
              >
                {enrolling ? 'Adding...' : '🗺️ Add to Schedule'}
              </button>

              <button onClick={handleDirectChat} className="btn-ghost" style={{ fontSize: '0.825rem' }}>
                ⚡ Ask Coach
              </button>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  )
}
