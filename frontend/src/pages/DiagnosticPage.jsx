import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { startDiagnostic, submitDiagnostic } from '../api/assessment'
import LoadingSpinner from '../components/LoadingSpinner'

export default function DiagnosticPage() {
  const { subjectId } = useParams()
  const navigate = useNavigate()
  const [assessment, setAssessment] = useState(null)
  const [answers, setAnswers] = useState({})
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [current, setCurrent] = useState(0)
  const [result, setResult] = useState(null)

  useEffect(() => {
    startDiagnostic(subjectId)
      .then(r => setAssessment(r.data))
      .catch(err => {
        console.error("Diagnostic start failed:", err)
        if (err.response?.status === 401) {
          navigate('/login')
        } else {
          alert(err.response?.data?.detail || "Could not start diagnostic for this subject.")
          navigate('/subjects')
        }
      })
      .finally(() => setLoading(false))
  }, [subjectId, navigate])

  if (loading) return <LoadingSpinner label="Preparing diagnostic benchmark assessment..." />
  if (!assessment) return null

  const questions = assessment.questions || []
  const q = questions[current]
  const total = questions.length

  const handleAnswer = (option) => {
    setAnswers(a => ({ ...a, [q.id]: option }))
  }

  const handleSubmit = async () => {
    setSubmitting(true)
    const answerList = questions.map(item => ({
      question_id: item.id,
      selected_answer: answers[item.id] || (item.options && item.options[0]) || "",
    }))
    try {
      const assessmentId = assessment.assessment_id || assessment.id
      const res = await submitDiagnostic({
        assessment_id: assessmentId,
        answers: answerList
      })
      setResult(res.data)
    } catch (err) {
      console.error("Diagnostic submit error:", err)
      alert(err.response?.data?.detail || 'Assessment submission failed. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  // Diagnostic Completion Report Card View
  if (result) {
    const scorePct = Math.round(result.overall_score || 0)
    const isPassing = scorePct >= 70

    return (
      <div className="bento-container" style={{ maxWidth: '720px' }}>
        <div className="bento-card" style={{ textAlign: 'center', padding: '3.5rem 2.5rem' }}>
          <div style={{ fontSize: '3.5rem', marginBottom: '1rem' }}>
            {isPassing ? '🎯' : '📊'}
          </div>
          <h2 style={{ fontSize: '1.75rem', fontWeight: 800, color: 'var(--text-main)', marginBottom: '0.4rem' }}>
            Diagnostic Benchmark Complete
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem', marginBottom: '1.75rem' }}>
            Subject: <strong style={{ color: 'var(--text-main)' }}>{assessment.subject_name || 'Selected Subject'}</strong>
          </p>

          <div style={{
            fontSize: '3.5rem',
            fontWeight: 800,
            color: isPassing ? 'var(--accent-emerald)' : '#818cf8',
            fontFamily: 'var(--font-mono)',
            marginBottom: '0.75rem'
          }}>
            {scorePct}%
          </div>

          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '1.75rem' }}>
            Answered <strong>{result.correct_answers}</strong> of <strong>{result.total_questions}</strong> questions accurately.
          </p>

          {/* Prerequisite Breakdown */}
          {result.topic_breakdown && result.topic_breakdown.length > 0 && (
            <div style={{ background: 'var(--bg-surface-elevated)', border: '1px solid var(--border-subtle)', borderRadius: '14px', padding: '1.25rem', margin: '0 auto 2rem auto', textAlign: 'left' }}>
              <span style={{ fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em', display: 'block', marginBottom: '0.85rem' }}>
                Prerequisite Mastery Analysis
              </span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem' }}>
                {result.topic_breakdown.map((tb, idx) => (
                  <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.875rem' }}>
                    <span style={{ color: 'var(--text-main)', fontWeight: 500 }}>{tb.topic_name}</span>
                    <span style={{
                      fontSize: '0.75rem',
                      fontWeight: 700,
                      padding: '0.2rem 0.6rem',
                      borderRadius: '999px',
                      background: tb.is_weak ? 'rgba(244, 63, 94, 0.15)' : 'rgba(16, 185, 129, 0.15)',
                      color: tb.is_weak ? '#fda4af' : '#6ee7b7',
                      border: tb.is_weak ? '1px solid rgba(244, 63, 94, 0.3)' : '1px solid rgba(16, 185, 129, 0.3)'
                    }}>
                      {tb.is_weak ? 'Prerequisite Gap Flagged' : 'Mastered'}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
            <button className="btn-secondary" onClick={() => navigate('/subjects')}>
              Change Subject
            </button>
            <button className="btn-primary" onClick={() => navigate(assessment.subject_id ? `/schedule?subject_id=${assessment.subject_id}` : '/schedule')}>
              Launch Prerequisite Schedule →
            </button>
          </div>
        </div>
      </div>
    )
  }

  const diffBadges = {
    easy: { bg: 'rgba(16, 185, 129, 0.15)', border: 'rgba(16, 185, 129, 0.35)', color: '#6ee7b7' },
    medium: { bg: 'rgba(245, 158, 11, 0.15)', border: 'rgba(245, 158, 11, 0.35)', color: '#fcd34d' },
    hard: { bg: 'rgba(244, 63, 94, 0.15)', border: 'rgba(244, 63, 94, 0.35)', color: '#fda4af' },
  }

  const currentDiff = diffBadges[q?.difficulty] || diffBadges.medium

  return (
    <div className="bento-container" style={{ maxWidth: '840px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
        <div>
          <span style={{ fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em', color: '#818cf8', fontWeight: 700 }}>
            Adaptive Diagnostic • {assessment.subject_name}
          </span>
          <h2 style={{ fontSize: '1.45rem', fontWeight: 800, color: 'var(--text-main)' }}>
            Knowledge Boundary Mapping
          </h2>
        </div>
        <span style={{ background: 'var(--bg-surface)', border: '1px solid var(--border-card)', borderRadius: '999px', padding: '0.35rem 0.9rem', fontSize: '0.85rem', fontWeight: 600, fontFamily: 'var(--font-mono)', color: '#a5b4fc' }}>
          {current + 1} of {total} Questions
        </span>
      </div>

      <div style={{ height: '6px', background: 'var(--bg-surface-elevated)', borderRadius: '999px', marginBottom: '2rem', overflow: 'hidden' }}>
        <div
          style={{
            height: '6px',
            background: 'linear-gradient(90deg, #6366f1, #06b6d4)',
            borderRadius: '999px',
            width: `${((current + 1) / total) * 100}%`,
            transition: 'width 0.3s ease'
          }}
        />
      </div>

      {q && (
        <div className="bento-card" style={{ marginBottom: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
            <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-subtle)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Question {current + 1}
            </span>
            <span
              style={{
                borderRadius: '999px',
                padding: '0.2rem 0.75rem',
                fontSize: '0.72rem',
                fontWeight: 700,
                textTransform: 'uppercase',
                letterSpacing: '0.04em',
                background: currentDiff.bg,
                border: `1px solid ${currentDiff.border}`,
                color: currentDiff.color,
              }}
            >
              {q.difficulty}
            </span>
          </div>

          <p style={{ fontSize: '1.2rem', fontWeight: 600, lineHeight: '1.6', color: 'var(--text-main)', marginBottom: '1.75rem' }}>
            {q.text}
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            {(q.options || []).map((opt, i) => {
              const isSelected = answers[q.id] === opt
              return (
                <button
                  key={i}
                  type="button"
                  className={`option-btn ${isSelected ? 'selected' : ''}`}
                  onClick={() => handleAnswer(opt)}
                >
                  <span className="option-letter">{String.fromCharCode(65 + i)}</span>
                  <span style={{ flex: 1, lineHeight: '1.45', fontWeight: isSelected ? 600 : 400 }}>{opt}</span>
                  <div className={`option-radio ${isSelected ? 'selected' : ''}`}>
                    {isSelected ? '✓' : ''}
                  </div>
                </button>
              )
            })}
          </div>
        </div>
      )}

      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        <button
          className="btn-secondary"
          onClick={() => setCurrent(c => c - 1)}
          disabled={current === 0}
        >
          ← Previous
        </button>

        {current < total - 1 ? (
          <button
            className="btn-primary"
            onClick={() => setCurrent(c => c + 1)}
            disabled={!answers[q?.id]}
          >
            Next Question →
          </button>
        ) : (
          <button
            className="btn-primary"
            onClick={handleSubmit}
            disabled={submitting || !answers[q?.id]}
          >
            {submitting ? 'Synthesizing Schedule...' : 'Submit Diagnostic →'}
          </button>
        )}
      </div>
    </div>
  )
}
