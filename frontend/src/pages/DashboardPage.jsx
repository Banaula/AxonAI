import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getMastery, resume } from '../api/student'
import { getWellbeingStatus } from '../api/wellbeing'
import { getSubjects } from '../api/curriculum'
import { useAuth } from '../context/AuthContext'
import LoadingSpinner from '../components/LoadingSpinner'
import TopicLaunchpadModal from '../components/TopicLaunchpadModal'

const SUBJECT_DETAILS = {
  'Operating Systems': {
    code: 'CS-301',
    icon: '💻',
    summary: 'Kernels, virtual memory paging, CPU scheduling, and concurrency.'
  },
  'Database Management Systems': {
    code: 'CS-302',
    icon: '🗄️',
    summary: 'SQL, normalization, B+ tree indexing, and ACID transactions.'
  },
  'Computer Networks': {
    code: 'CS-303',
    icon: '🌐',
    summary: 'OSI layers, TCP/IP flow control, routing, and network protocols.'
  },
  'Data Structures & Algorithms': {
    code: 'CS-304',
    icon: '⚡',
    summary: 'Big-O complexity, trees, graphs, greedy, and dynamic programming.'
  },
  'System Design & Distributed Systems': {
    code: 'CS-305',
    icon: '🏗️',
    summary: 'Scaling, load balancing, consistent hashing, sharding, and CAP.'
  }
}

export default function DashboardPage() {
  const { user } = useAuth()
  const [mastery, setMastery] = useState([])
  const [wellbeing, setWellbeing] = useState(null)
  const [resumeData, setResumeData] = useState(null)
  const [subjects, setSubjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [activeTopicQuery, setActiveTopicQuery] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    Promise.all([
      getMastery().catch(() => ({ data: [] })),
      getWellbeingStatus().catch(() => ({ data: null })),
      resume().catch(() => ({ data: null })),
      getSubjects().catch(() => ({ data: [] }))
    ])
      .then(([mr, wr, rr, sr]) => {
        setMastery(mr.data || [])
        setWellbeing(wr.data)
        setResumeData(rr.data)
        setSubjects(sr.data || [])
      })
      .catch(err => console.error('Error loading dashboard data:', err))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <LoadingSpinner label="Loading workspace..." />

  const studentName = user?.name || user?.full_name || 'Learner'
  const activeTracks = resumeData?.active_tracks || []

  const masteredCount = mastery.filter(m => {
    const s = m.mastery_score > 1 ? m.mastery_score / 100 : m.mastery_score
    return s >= 0.7
  }).length

  const completionPct = mastery.length > 0
    ? Math.round((masteredCount / mastery.length) * 100)
    : 0

  const verifiedSubjects = subjects.filter(s => SUBJECT_DETAILS[s.name]).length > 0
    ? subjects.filter(s => SUBJECT_DETAILS[s.name])
    : Object.keys(SUBJECT_DETAILS).map((name, i) => ({
        id: i + 1,
        name,
        description: SUBJECT_DETAILS[name].summary
      }))

  return (
    <div className="dashboard-wrapper">
      {/* 1. Compact Header */}
      <section className="dashboard-header-section" style={{ alignItems: 'center' }}>
        <div className="dashboard-header-content">
          <h1 className="dashboard-title">Welcome back, {studentName}</h1>
          <p className="dashboard-subtitle">
            Continue an active study track, search any topic above, or study from your uploaded PDFs.
          </p>
        </div>

        <div className="dashboard-header-actions">
          <button className="btn-primary-spacious" onClick={() => navigate('/subjects')}>
            📚 Browse Subjects
          </button>
          <button className="btn-secondary-spacious" onClick={() => navigate('/documents')}>
            📄 PDF Notes
          </button>
        </div>
      </section>

      {/* 2. Primary Action: Active Study Tracks (or Clean Onboarding for New Users) */}
      <section className="dashboard-section">
        {activeTracks.length > 0 ? (
          <div style={{
            background: 'var(--bg-surface)',
            border: '1px solid var(--border-card)',
            borderRadius: '16px',
            padding: '1.35rem',
            boxShadow: 'var(--shadow-card)'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.5rem' }}>
              <h2 className="section-heading" style={{ margin: 0, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span>📍 Active Study Sessions</span>
                <span style={{
                  fontSize: '0.75rem',
                  fontWeight: 700,
                  padding: '0.15rem 0.55rem',
                  borderRadius: '999px',
                  background: 'rgba(99, 102, 241, 0.14)',
                  color: 'var(--text-accent)'
                }}>
                  {activeTracks.length}
                </span>
              </h2>
              <button
                onClick={() => navigate('/schedule')}
                style={{
                  background: 'transparent',
                  border: 'none',
                  color: 'var(--text-accent)',
                  fontSize: '0.825rem',
                  fontWeight: 600,
                  cursor: 'pointer'
                }}
              >
                Full Schedule →
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: activeTracks.length > 1 ? 'repeat(auto-fit, minmax(290px, 1fr))' : '1fr', gap: '1rem' }}>
              {activeTracks.map(track => (
                <div
                  key={track.subject_id}
                  style={{
                    background: 'var(--bg-surface-elevated)',
                    border: '1px solid var(--border-subtle)',
                    borderRadius: '12px',
                    padding: '1.1rem',
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between',
                    gap: '0.85rem'
                  }}
                >
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem', gap: '0.5rem' }}>
                      <h4 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                        {track.subject_name}
                      </h4>
                      <span style={{
                        fontSize: '0.72rem',
                        fontWeight: 700,
                        padding: '0.12rem 0.5rem',
                        borderRadius: '999px',
                        background: track.progress_percentage === 100 ? 'rgba(16, 185, 129, 0.16)' : 'rgba(99, 102, 241, 0.16)',
                        color: track.progress_percentage === 100 ? 'var(--text-emerald)' : 'var(--text-accent)',
                        flexShrink: 0
                      }}>
                        {track.progress_percentage}%
                      </span>
                    </div>

                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.6rem' }}>
                      Next: <strong style={{ color: 'var(--text-main)' }}>{track.next_topic_name}</strong>
                    </div>

                    <div style={{ background: 'var(--bg-pill)', borderRadius: '999px', height: '6px', overflow: 'hidden' }}>
                      <div
                        style={{
                          width: `${track.progress_percentage}%`,
                          background: 'linear-gradient(90deg, #6366f1, #06b6d4)',
                          height: '6px',
                          borderRadius: '999px'
                        }}
                      />
                    </div>
                  </div>

                  <div style={{ display: 'flex', gap: '0.55rem' }}>
                    <button
                      className="btn-primary btn-sm"
                      onClick={() => navigate(`/schedule?subject_id=${track.subject_id}`)}
                      style={{ flex: 1 }}
                    >
                      Continue →
                    </button>
                    {track.next_topic_id && (
                      <button
                        className="btn-secondary btn-sm"
                        onClick={() => navigate(`/tutor?topic_id=${track.next_topic_id}&prompt=${encodeURIComponent(`Let's study ${track.next_topic_name}. Explain clearly with examples.`)}`)}
                      >
                        🤖 Coach
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <div className="hero-action-card welcome-mode">
            <div className="hero-action-badge">Getting Started</div>
            <div className="hero-action-body">
              <div className="hero-action-info">
                <h3 className="hero-action-title">Start Your First Adaptive Track</h3>
                <p className="hero-action-details" style={{ marginBottom: 0 }}>
                  1. Pick a subject below or search any topic above &nbsp;→&nbsp; 2. Take a quick 5-question check &nbsp;→&nbsp; 3. Follow your tailored plan.
                </p>
              </div>
              <button className="btn-hero-primary" onClick={() => navigate('/subjects')}>
                Choose Subject →
              </button>
            </div>
          </div>
        )}
      </section>

      {/* 3. Compact Key Metrics Strip */}
      <section className="dashboard-section">
        <div className="metrics-spacious-grid">
          <div className="metric-box" style={{ padding: '1rem 1.25rem' }}>
            <div className="metric-box-header" style={{ marginBottom: '0.35rem' }}>
              <span className="metric-box-icon">🎯</span>
              <span className="metric-box-title">Mastered Topics</span>
            </div>
            <div className="metric-box-value" style={{ fontSize: '1.55rem', marginBottom: '0.35rem' }}>
              {masteredCount} <span className="metric-box-total">/ {mastery.length || 0}</span>
            </div>
            <div className="metric-box-caption">{completionPct}% mastery rate (≥ 70%)</div>
          </div>

          <div className="metric-box" style={{ padding: '1rem 1.25rem' }}>
            <div className="metric-box-header" style={{ marginBottom: '0.35rem' }}>
              <span className="metric-box-icon">⏱️</span>
              <span className="metric-box-title">Daily Pace</span>
            </div>
            <div className="metric-box-value" style={{ fontSize: '1.55rem', marginBottom: '0.35rem' }}>
              {wellbeing?.recommended_daily_topics ?? 2} <span className="metric-box-total">Topics / Day</span>
            </div>
            <div className="metric-box-caption">Calibrated cognitive load</div>
          </div>

          <div className="metric-box" style={{ padding: '1rem 1.25rem' }}>
            <div className="metric-box-header" style={{ marginBottom: '0.35rem' }}>
              <span className="metric-box-icon">📚</span>
              <span className="metric-box-title">Active Tracks</span>
            </div>
            <div className="metric-box-value" style={{ fontSize: '1.55rem', marginBottom: '0.35rem' }}>
              {activeTracks.length} <span className="metric-box-total">Enrolled</span>
            </div>
            <div className="metric-box-caption">Multi-subject schedule sync</div>
          </div>
        </div>
      </section>

      {/* 4. Quick Subject Shelf */}
      <section className="dashboard-section" style={{ marginBottom: 0 }}>
        <div className="section-title-wrap" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div>
            <h2 className="section-heading">Core Knowledge Base</h2>
            <p className="section-subtext">Grounded in verified textbooks & notes, or upload your own PDFs.</p>
          </div>
          <button
            onClick={() => navigate('/subjects')}
            style={{ background: 'transparent', border: 'none', color: 'var(--text-accent)', fontSize: '0.825rem', fontWeight: 600, cursor: 'pointer' }}
          >
            View All Subjects →
          </button>
        </div>

        <div className="subject-cards-grid">
          {verifiedSubjects.map(s => {
            const meta = SUBJECT_DETAILS[s.name] || {
              code: 'CORE',
              icon: '📖',
              summary: s.description || 'Core learning track.'
            }
            const enrolledTrack = activeTracks.find(t => t.subject_id === s.id)

            return (
              <div
                key={s.id}
                className="course-shelf-card"
                onClick={() => {
                  if (enrolledTrack) {
                    navigate(`/schedule?subject_id=${s.id}`)
                  } else {
                    setActiveTopicQuery(s.name)
                  }
                }}
                style={{ borderColor: enrolledTrack ? 'var(--primary)' : undefined }}
              >
                <div className="course-card-top">
                  <span className="course-icon">{meta.icon}</span>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    {enrolledTrack && (
                      <span style={{
                        fontSize: '0.68rem',
                        fontWeight: 700,
                        background: 'rgba(16, 185, 129, 0.14)',
                        color: 'var(--text-emerald)',
                        borderRadius: '999px',
                        padding: '0.12rem 0.45rem'
                      }}>
                        {enrolledTrack.progress_percentage}%
                      </span>
                    )}
                    <span className="course-code-badge">{meta.code}</span>
                  </div>
                </div>
                <h3 className="course-name">{s.name}</h3>
                <p className="course-desc">{meta.summary}</p>
                <div className="course-card-action">
                  <span className="course-launch-btn">
                    {enrolledTrack ? 'Continue Track →' : 'Start Track →'}
                  </span>
                </div>
              </div>
            )
          })}

          <div
            className="course-shelf-card"
            onClick={() => navigate('/documents')}
            style={{
              borderStyle: 'dashed',
              borderColor: 'var(--primary)',
              justifyContent: 'center',
              alignItems: 'center',
              textAlign: 'center'
            }}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.4rem' }}>📄</div>
            <h3 className="course-name" style={{ color: 'var(--text-accent)' }}>Upload PDF Notes</h3>
            <p className="course-desc" style={{ marginBottom: '0.5rem' }}>
              Learn directly from your slides, textbooks, or study guides.
            </p>
            <span className="course-launch-btn">+ Upload PDF →</span>
          </div>
        </div>
      </section>

      {activeTopicQuery && (
        <TopicLaunchpadModal
          query={activeTopicQuery}
          onClose={() => setActiveTopicQuery(null)}
        />
      )}
    </div>
  )
}
