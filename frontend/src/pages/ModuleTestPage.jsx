import { useEffect, useState } from 'react'
import { useParams, useSearchParams, useNavigate } from 'react-router-dom'
import { startPostModule, submitPostModule } from '../api/assessment'
import { completeItem } from '../api/schedule'
import { getQuestionHint } from '../api/wellbeing'
import LoadingSpinner from '../components/LoadingSpinner'

export default function ModuleTestPage() {
  const { topicId } = useParams()
  const [searchParams] = useSearchParams()
  const scheduleId = searchParams.get('schedule_id')
  const navigate = useNavigate()

  const [assessment, setAssessment] = useState(null)
  const [answers, setAnswers] = useState({})
  const [current, setCurrent] = useState(0)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState(null)
  const [hint, setHint] = useState(null)
  const [hintLoading, setHintLoading] = useState(false)

  useEffect(() => {
    startPostModule(topicId)
      .then(r => setAssessment(r.data))
      .catch(err => console.error("Error starting module quiz:", err))
      .finally(() => setLoading(false))
  }, [topicId])

  const fetchHint = async (qId) => {
    setHintLoading(true)
    try {
      const r = await getQuestionHint(qId)
      setHint(r.data)
    } catch {
      // ignore
    } finally {
      setHintLoading(false)
    }
  }

  const handleSubmit = async () => {
    setSubmitting(true)
    const questions = assessment.questions || []
    const answerList = questions.map(q => ({
      question_id: q.id,
      selected_answer: answers[q.id] || q.options[0],
    }))
    try {
      const r = await submitPostModule({ assessment_id: assessment.assessment_id, answers: answerList })
      if (scheduleId && r.data?.passed) {
        await completeItem(scheduleId).catch(() => {})
      }
      setResult(r.data)
    } catch {
      alert('Submission failed. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) return <LoadingSpinner label="Loading module assessment..." />

  if (result) {
    const isMastered = result.mastery_score >= 0.7
    return (
      <div className="bento-container" style={{ maxWidth: '680px' }}>
        <div className="bento-card" style={{ textAlign: 'center', padding: '3.5rem 2rem' }}>
          <div style={{ fontSize: '3.5rem', marginBottom: '1rem' }}>
            {isMastered ? '🏆' : '📚'}
          </div>
          <h2 style={{ fontSize: '1.75rem', fontWeight: 800, color: 'var(--text-main)', marginBottom: '0.35rem' }}>
            {isMastered ? 'Module Mastered!' : 'Prerequisite Review Scheduled'}
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '1.5rem' }}>
            Topic: <strong style={{ color: 'var(--text-main)' }}>{result.topic_name}</strong>
          </p>

          <div style={{ fontSize: '3.5rem', fontWeight: 800, color: isMastered ? 'var(--accent-emerald)' : '#818cf8', fontFamily: 'var(--font-mono)', marginBottom: '1rem' }}>
            {Math.round(result.mastery_score * 100)}%
          </div>

          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '440px', margin: '0 auto 2rem auto' }}>
            {isMastered
              ? 'Great job! You have satisfied the mastery threshold (≥70%) for this topic. AxonAI updated your learning schedule and unlocked subsequent milestones.'
              : 'Your score was below 70%. Milestone remains pending. Review key concepts with the Socratic AI Coach, then re-take the quiz to master this module!'}
          </p>

          <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'center', flexWrap: 'wrap' }}>
            <button className="btn-secondary" onClick={() => navigate('/schedule')}>
              Back to Schedule
            </button>
            {!isMastered && (
              <>
                <button 
                  className="btn-secondary" 
                  onClick={() => navigate(`/tutor?topic_id=${topicId}&prompt=${encodeURIComponent(`I scored below 70% on the quiz for ${result.topic_name}. Please explain the fundamental mechanics and key concepts to help me clear my doubts.`)}`)} 
                  style={{ borderColor: 'rgba(168, 85, 247, 0.4)', color: '#d8b4fe' }}
                >
                  🤖 Review with AI Coach
                </button>
                <button
                  className="btn-primary"
                  onClick={() => {
                    setResult(null)
                    setAnswers({})
                    setCurrent(0)
                  }}
                  style={{ background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)' }}
                >
                  🔄 Retake Quiz
                </button>
              </>
            )}
            <button className="btn-primary" onClick={() => navigate('/progress')}>
              View Telemetry Report →
            </button>
          </div>
        </div>
      </div>
    )
  }

  if (!assessment || !assessment.questions || assessment.questions.length === 0) {
    return (
      <div className="bento-container">
        <div className="bento-card" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: 'var(--text-muted)', marginBottom: '1rem' }}>No questions available for this module yet.</p>
          <button className="btn-primary" onClick={() => navigate('/schedule')}>Back to Schedule</button>
        </div>
      </div>
    )
  }

  const questions = assessment.questions
  const q = questions[current]
  const total = questions.length

  return (
    <div className="bento-container" style={{ maxWidth: '840px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
        <div>
          <span style={{ fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em', color: '#818cf8', fontWeight: 700 }}>
            Post-Module Assessment
          </span>
          <h2 style={{ fontSize: '1.45rem', fontWeight: 800, color: 'var(--text-main)' }}>
            Knowledge Verification Quiz
          </h2>
        </div>
        <span style={{ background: 'var(--bg-surface)', border: '1px solid var(--border-card)', borderRadius: '999px', padding: '0.35rem 0.9rem', fontSize: '0.85rem', fontWeight: 600, fontFamily: 'var(--font-mono)', color: '#a5b4fc' }}>
          {current + 1} of {total} Questions
        </span>
      </div>

      <div style={{ height: '6px', background: 'var(--bg-surface-elevated)', borderRadius: '999px', marginBottom: '2rem', overflow: 'hidden' }}>
        <div style={{ height: '6px', background: 'linear-gradient(90deg, #6366f1, #06b6d4)', borderRadius: '999px', width: `${((current + 1) / total) * 100}%`, transition: 'width 0.3s ease' }} />
      </div>

      <div className="bento-card" style={{ marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
          <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-subtle)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Question {current + 1}
          </span>
          <button
            className="btn-ghost btn-sm"
            style={{ color: '#fcd34d', border: '1px solid rgba(245, 158, 11, 0.3)' }}
            onClick={() => fetchHint(q.id)}
            disabled={hintLoading}
          >
            {hintLoading ? 'Loading hint...' : '💡 Get AI Hint'}
          </button>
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
                onClick={() => setAnswers(a => ({ ...a, [q.id]: opt }))}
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

        {hint && (
          <div style={{ background: 'rgba(245, 158, 11, 0.12)', border: '1px solid rgba(245, 158, 11, 0.3)', borderRadius: '10px', padding: '0.85rem 1.15rem', marginTop: '1.25rem', fontSize: '0.875rem', color: '#fcd34d' }}>
            <strong>💡 Context Hint:</strong> {hint.hint || hint.text || JSON.stringify(hint)}
          </div>
        )}
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        <button className="btn-secondary" onClick={() => setCurrent(c => c - 1)} disabled={current === 0}>
          ← Previous
        </button>

        {current < total - 1 ? (
          <button className="btn-primary" onClick={() => setCurrent(c => c + 1)} disabled={!answers[q.id]}>
            Next Question →
          </button>
        ) : (
          <button className="btn-primary" onClick={handleSubmit} disabled={submitting || !answers[q.id]}>
            {submitting ? 'Evaluating...' : 'Submit Answers ✓'}
          </button>
        )}
      </div>
    </div>
  )
}
