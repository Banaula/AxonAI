import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getProgressReport, resume } from '../api/student'
import { getSubjects } from '../api/curriculum'
import WellbeingBanner from '../components/WellbeingBanner'
import MasteryBadge from '../components/MasteryBadge'
import LoadingSpinner from '../components/LoadingSpinner'

const DEFAULT_SUBJECTS = [
  { id: 1, name: 'Operating Systems', icon: '💻' },
  { id: 2, name: 'Database Management Systems', icon: '🗄️' },
  { id: 3, name: 'Computer Networks', icon: '🌐' },
  { id: 4, name: 'Data Structures & Algorithms', icon: '⚡' },
  { id: 5, name: 'System Design & Distributed Systems', icon: '🏗️' },
]

export default function ProgressPage() {
  const [subjects, setSubjects] = useState(DEFAULT_SUBJECTS)
  const [activeSubjectId, setActiveSubjectId] = useState(null)
  const [report, setReport] = useState(null)
  const [loadingSubjects, setLoadingSubjects] = useState(true)
  const [loadingReport, setLoadingReport] = useState(true)
  const navigate = useNavigate()

  // Load dynamic subjects & active tracks so custom searched topics also appear
  useEffect(() => {
    Promise.all([
      getSubjects().catch(() => ({ data: [] })),
      resume().catch(() => ({ data: null }))
    ])
      .then(([subRes, resRes]) => {
        const dbSubjects = Array.isArray(subRes.data) ? subRes.data : []
        const activeTracks = resRes.data?.active_tracks || []

        const coreNames = new Set(DEFAULT_SUBJECTS.map(d => d.name.toLowerCase()))
        const combinedMap = new Map()
        for (const t of activeTracks) {
          combinedMap.set(t.subject_id, { id: t.subject_id, name: t.subject_name, icon: '⚡' })
        }
        for (const s of dbSubjects) {
          if (coreNames.has(s.name.toLowerCase()) && !combinedMap.has(s.id)) {
            combinedMap.set(s.id, { id: s.id, name: s.name, icon: '📚' })
          }
        }

        const list = combinedMap.size > 0 ? Array.from(combinedMap.values()) : DEFAULT_SUBJECTS
        setSubjects(list)
        // Prefer an actively enrolled subject first
        const firstId = activeTracks[0]?.subject_id || list[0]?.id || 1
        setActiveSubjectId(firstId)
      })
      .finally(() => setLoadingSubjects(false))
  }, [])

  useEffect(() => {
    if (!activeSubjectId) return
    setLoadingReport(true)
    getProgressReport(activeSubjectId)
      .then(r => setReport(r.data))
      .catch(() => setReport(null))
      .finally(() => setLoadingReport(false))
  }, [activeSubjectId])

  const STATUS_ORDER = ['mastered', 'learning', 'struggling', 'not_started']

  if (loadingSubjects) return <LoadingSpinner label="Loading progress overview..." />

  return (
    <div className="dashboard-wrapper">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 className="dashboard-title">Progress & Mastery</h1>
          <p className="dashboard-subtitle">
            Track topic mastery scores, assessment history, and weak concepts across all subjects.
          </p>
        </div>

        <button className="btn-secondary-spacious" onClick={() => navigate('/schedule')}>
          🗺️ View Schedule
        </button>
      </div>

      {/* Subject Tabs (Dynamic across active tracks + core subjects, wrapped cleanly) */}
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
        {subjects.map(s => {
          const isActive = s.id === activeSubjectId
          return (
            <button
              key={s.id}
              onClick={() => setActiveSubjectId(s.id)}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.45rem',
                padding: '0.5rem 0.95rem',
                borderRadius: '999px',
                background: isActive ? 'var(--primary)' : 'var(--bg-surface)',
                color: isActive ? '#ffffff' : 'var(--text-muted)',
                border: isActive ? '1px solid var(--primary)' : '1px solid var(--border-card)',
                fontWeight: 600,
                fontSize: '0.825rem',
                cursor: 'pointer',
                whiteSpace: 'nowrap'
              }}
            >
              <span>{s.name}</span>
            </button>
          )
        })}
      </div>

      <WellbeingBanner />

      {loadingReport ? (
        <LoadingSpinner label="Loading subject metrics..." />
      ) : !report ? (
        <div className="bento-card" style={{ textAlign: 'center', padding: '3rem 1.5rem' }}>
          <h3 style={{ color: 'var(--text-main)', marginBottom: '0.4rem' }}>No Assessment Data Yet</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '420px', margin: '0 auto 1.25rem auto' }}>
            Complete the quick baseline quiz for this subject to start tracking mastery.
          </p>
          <button className="btn-primary btn-sm" onClick={() => navigate(`/diagnostic/${activeSubjectId}`)}>
            Start Baseline Quiz →
          </button>
        </div>
      ) : (
        <>
          <div className="metrics-spacious-grid" style={{ marginBottom: '1.5rem' }}>
            <div className="metric-box" style={{ padding: '1rem 1.25rem' }}>
              <div className="metric-box-header" style={{ marginBottom: '0.3rem' }}>
                <span className="metric-box-icon">📈</span>
                <span className="metric-box-title">Completion</span>
              </div>
              <div className="metric-box-value" style={{ fontSize: '1.6rem', color: 'var(--text-emerald)', marginBottom: '0.2rem' }}>
                {report.overall_progress_percentage}%
              </div>
              <div className="metric-box-caption">Completed milestones</div>
            </div>

            <div className="metric-box" style={{ padding: '1rem 1.25rem' }}>
              <div className="metric-box-header" style={{ marginBottom: '0.3rem' }}>
                <span className="metric-box-icon">🎯</span>
                <span className="metric-box-title">Overall Mastery</span>
              </div>
              <div className="metric-box-value" style={{ fontSize: '1.6rem', color: 'var(--text-accent)', marginBottom: '0.2rem' }}>
                {report.overall_mastery_percentage}%
              </div>
              <div className="metric-box-caption">Weighted quiz accuracy</div>
            </div>

            <div className="metric-box" style={{ padding: '1rem 1.25rem' }}>
              <div className="metric-box-header" style={{ marginBottom: '0.3rem' }}>
                <span className="metric-box-icon">🏆</span>
                <span className="metric-box-title">Topics Mastered</span>
              </div>
              <div className="metric-box-value" style={{ fontSize: '1.6rem', color: 'var(--text-cyan)', marginBottom: '0.2rem' }}>
                {report.mastered_topics_count} <span className="metric-box-total">/ {(report.topic_details || []).length}</span>
              </div>
              <div className="metric-box-caption">
                {report.struggling_topics_count > 0
                  ? `${report.struggling_topics_count} topic(s) need review`
                  : 'On track'}
              </div>
            </div>
          </div>

          <div className="bento-card" style={{ padding: '1.25rem' }}>
            <div className="bento-card-header" style={{ marginBottom: '0.85rem' }}>
              <h3 className="bento-card-title">{report.subject_name} Breakdown</h3>
            </div>

            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid var(--border-subtle)', textAlign: 'left' }}>
                    <th style={{ padding: '0.75rem', color: 'var(--text-subtle)', fontSize: '0.72rem', textTransform: 'uppercase' }}>Topic</th>
                    <th style={{ padding: '0.75rem', color: 'var(--text-subtle)', fontSize: '0.72rem', textTransform: 'uppercase' }}>Mastery</th>
                    <th style={{ padding: '0.75rem', color: 'var(--text-subtle)', fontSize: '0.72rem', textTransform: 'uppercase', textAlign: 'center' }}>Attempts</th>
                    <th style={{ padding: '0.75rem', color: 'var(--text-subtle)', fontSize: '0.72rem', textTransform: 'uppercase' }}>Status</th>
                    <th style={{ padding: '0.75rem', color: 'var(--text-subtle)', fontSize: '0.72rem', textTransform: 'uppercase' }}>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {[...(report.topic_details || [])]
                    .sort((a, b) => STATUS_ORDER.indexOf(a.status) - STATUS_ORDER.indexOf(b.status))
                    .map(t => (
                      <tr key={t.topic_id} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                        <td style={{ padding: '0.85rem 0.75rem', fontWeight: 600, color: 'var(--text-main)' }}>
                          <div>{t.topic_name}</div>
                          {t.unit && <div style={{ fontSize: '0.72rem', color: 'var(--text-subtle)', fontWeight: 400 }}>{t.unit}</div>}
                        </td>
                        <td style={{ padding: '0.85rem 0.75rem', minWidth: '140px' }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <div style={{ flex: 1, background: 'var(--bg-surface-elevated)', borderRadius: '999px', height: '6px' }}>
                              <div style={{ width: `${t.mastery_score}%`, background: 'linear-gradient(90deg, #6366f1, #06b6d4)', borderRadius: '999px', height: '6px' }} />
                            </div>
                            <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>
                              {t.mastery_score}%
                            </span>
                          </div>
                        </td>
                        <td style={{ padding: '0.85rem 0.75rem', textAlign: 'center', color: 'var(--text-muted)' }}>{t.attempt_count}</td>
                        <td style={{ padding: '0.85rem 0.75rem' }}>
                          <MasteryBadge score={t.mastery_score} status={t.status} />
                        </td>
                        <td style={{ padding: '0.85rem 0.75rem' }}>
                          <button
                            onClick={() => navigate(`/tutor?topic_id=${t.topic_id}&prompt=${encodeURIComponent(`Help me review ${t.topic_name}.`)}`)}
                            className="btn-secondary btn-sm"
                            style={{ padding: '0.3rem 0.65rem', fontSize: '0.75rem' }}
                          >
                            🤖 Review
                          </button>
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
