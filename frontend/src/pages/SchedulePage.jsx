import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { getSchedule, completeItem } from '../api/schedule'
import { getStudyNotesForTopic } from '../data/studyNotes'
import LoadingSpinner from '../components/LoadingSpinner'

const RESOURCE_CONFIG = {
  video: { icon: '🎬', label: 'Video Lecture', badge: '1. Video', color: 'rgba(239, 68, 68, 0.14)', text: '#ef4444' },
  pdf: { icon: '📄', label: 'Study Notes & Guide', badge: '2. Notes', color: 'rgba(59, 130, 246, 0.14)', text: '#3b82f6' },
  tutor_chat: { icon: '🤖', label: 'Interactive AI Coach', badge: '3. Coach', color: 'rgba(139, 92, 246, 0.14)', text: '#8b5cf6' },
  practice: { icon: '✏️', label: 'Verification Quiz', badge: '4. Quiz', color: 'rgba(16, 185, 129, 0.14)', text: '#10b981' },
}

export default function SchedulePage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const initialSubjectId = searchParams.get('subject_id') ? Number(searchParams.get('subject_id')) : 'all'

  const [scheduleData, setScheduleData] = useState({ items: [], total: 0, completed: 0, progress: 0, activeSubjects: [] })
  const [selectedSubjectId, setSelectedSubjectId] = useState(initialSubjectId)
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('pending')
  const [completing, setCompleting] = useState(null)
  const [activeNoteItem, setActiveNoteItem] = useState(null)
  const [activeVideoItem, setActiveVideoItem] = useState(null)
  const [copiedCode, setCopiedCode] = useState(false)
  const navigate = useNavigate()

  const load = () => {
    setLoading(true)
    getSchedule()
      .then(r => {
        const raw = r.data || {}
        const items = Array.isArray(raw.items) ? raw.items : []
        const activeSubjects = Array.isArray(raw.active_subjects) ? raw.active_subjects : []
        const completed = raw.completed_items ?? items.filter(i => i && i.status === 'completed').length
        const total = raw.total_items ?? items.length
        const progress = raw.progress_percentage ?? (total > 0 ? Math.round((completed / total) * 100) : 0)
        setScheduleData({ items, total, completed, progress, activeSubjects })
      })
      .catch(() => {
        setScheduleData({ items: [], total: 0, completed: 0, progress: 0, activeSubjects: [] })
      })
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load()
    const handleRefresh = () => load()
    window.addEventListener('axonai-schedule-updated', handleRefresh)
    return () => window.removeEventListener('axonai-schedule-updated', handleRefresh)
  }, [])

  useEffect(() => {
    const subParam = searchParams.get('subject_id')
    if (subParam) {
      const targetId = Number(subParam)
      setSelectedSubjectId(targetId)
      // If navigating to a newly enrolled subject not yet in cached activeSubjects, re-fetch
      if (!loading && scheduleData.activeSubjects.length > 0 && !scheduleData.activeSubjects.some(s => s.subject_id === targetId)) {
        load()
      }
    }
  }, [searchParams])

  const handleSelectTrack = (subId) => {
    setSelectedSubjectId(subId)
    if (subId === 'all') {
      setSearchParams({})
    } else {
      setSearchParams({ subject_id: subId })
    }
  }

  const handleLaunchItem = (item) => {
    if (item.resource_type === 'video') {
      setActiveVideoItem(item)
      return
    }
    if (item.resource_type === 'pdf') {
      setActiveNoteItem(item)
      return
    }
    if (item.resource_type === 'tutor_chat') {
      navigate(`/tutor?topic_id=${item.topic_id}&schedule_id=${item.id}&prompt=${encodeURIComponent(`Teach me ${item.topic_name}. Explain step-by-step with examples.`)}`)
      return
    }
    if (item.resource_type === 'practice') {
      navigate(`/module-test/${item.topic_id}?schedule_id=${item.id}`)
    }
  }

  const handleMarkItemDone = async (itemId) => {
    setCompleting(itemId)
    try {
      await completeItem(itemId)
      load()
    } catch (err) {
      console.error('Complete item error:', err)
    } finally {
      setCompleting(null)
    }
  }

  const getYouTubeEmbed = (url) => {
    if (!url) return null
    try {
      const m = url.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?v=|embed\/))([a-zA-Z0-9_-]{11})/)
      if (m && m[1]) return `https://www.youtube.com/embed/${m[1]}?autoplay=1`
    } catch {}
    return null
  }

  const copyCodeToClipboard = (text) => {
    navigator.clipboard.writeText(text)
    setCopiedCode(true)
    setTimeout(() => setCopiedCode(false), 2000)
  }

  if (loading) return <LoadingSpinner label="Loading your study schedule..." />

  const allItems = scheduleData.items || []
  const subjectItems = selectedSubjectId === 'all'
    ? allItems
    : allItems.filter(i => i.subject_id === selectedSubjectId)

  const pending = subjectItems.filter(s => s && s.status === 'pending')
  const completed = subjectItems.filter(s => s && s.status === 'completed')

  const displayedItems = filter === 'all'
    ? subjectItems
    : filter === 'completed'
      ? completed
      : pending

  const currentSubjectMeta = scheduleData.activeSubjects.find(s => s.subject_id === selectedSubjectId)

  return (
    <div className="dashboard-wrapper">
      {/* Compact Header + Filter Switch */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 className="dashboard-title">
            {selectedSubjectId === 'all' ? 'Study Schedule' : `${currentSubjectMeta?.subject_name || 'Subject'} Schedule`}
          </h1>
          <p className="dashboard-subtitle">
            Follow milestones in order from foundational concepts to verification quizzes.
          </p>
        </div>

        <div style={{ display: 'flex', gap: '0.35rem', background: 'var(--bg-surface)', padding: '0.3rem', borderRadius: '10px', border: '1px solid var(--border-card)' }}>
          {[
            { id: 'pending', label: `Pending (${pending.length})` },
            { id: 'completed', label: `Completed (${completed.length})` },
            { id: 'all', label: `All (${subjectItems.length})` },
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setFilter(tab.id)}
              style={{
                background: filter === tab.id ? 'var(--primary)' : 'transparent',
                color: filter === tab.id ? '#ffffff' : 'var(--text-muted)',
                border: 'none',
                borderRadius: '7px',
                padding: '0.35rem 0.8rem',
                fontSize: '0.8rem',
                fontWeight: 600,
                cursor: 'pointer'
              }}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Multi-Subject Tabs */}
      {scheduleData.activeSubjects.length > 0 && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          marginBottom: '1.25rem',
          overflowX: 'auto',
          paddingBottom: '0.5rem',
          borderBottom: '1px solid var(--border-subtle)'
        }}>
          <button
            onClick={() => handleSelectTrack('all')}
            style={{
              background: selectedSubjectId === 'all' ? 'var(--primary)' : 'var(--bg-surface)',
              border: selectedSubjectId === 'all' ? '1px solid var(--primary)' : '1px solid var(--border-card)',
              color: selectedSubjectId === 'all' ? '#ffffff' : 'var(--text-muted)',
              borderRadius: '999px',
              padding: '0.35rem 0.9rem',
              fontSize: '0.8rem',
              fontWeight: 600,
              cursor: 'pointer',
              whiteSpace: 'nowrap'
            }}
          >
            All Tracks ({allItems.length})
          </button>

          {scheduleData.activeSubjects.map(sub => {
            const isSelected = selectedSubjectId === sub.subject_id
            return (
              <button
                key={sub.subject_id}
                onClick={() => handleSelectTrack(sub.subject_id)}
                style={{
                  background: isSelected ? 'var(--primary)' : 'var(--bg-surface)',
                  border: isSelected ? '1px solid var(--primary)' : '1px solid var(--border-card)',
                  color: isSelected ? '#ffffff' : 'var(--text-main)',
                  borderRadius: '999px',
                  padding: '0.35rem 0.9rem',
                  fontSize: '0.8rem',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.4rem',
                  whiteSpace: 'nowrap'
                }}
              >
                <span>{sub.subject_name}</span>
                <span style={{ opacity: 0.85, fontSize: '0.72rem' }}>
                  {sub.progress_percentage}%
                </span>
              </button>
            )
          })}

          <button
            onClick={() => navigate('/subjects')}
            style={{
              background: 'transparent',
              border: '1px dashed var(--border-card)',
              color: 'var(--text-accent)',
              borderRadius: '999px',
              padding: '0.35rem 0.8rem',
              fontSize: '0.78rem',
              fontWeight: 600,
              cursor: 'pointer',
              whiteSpace: 'nowrap',
              marginLeft: 'auto'
            }}
          >
            + Add Subject
          </button>
        </div>
      )}

      {/* Progress Bar */}
      {subjectItems.length > 0 && (
        <div style={{
          background: 'var(--bg-surface)',
          border: '1px solid var(--border-card)',
          borderRadius: '12px',
          padding: '1rem 1.25rem',
          marginBottom: '1.25rem'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem', fontSize: '0.825rem' }}>
            <span style={{ color: 'var(--text-muted)', fontWeight: 500 }}>
              {selectedSubjectId === 'all' ? 'Overall Progress' : `${currentSubjectMeta?.subject_name || 'Subject'} Progress`}
            </span>
            <span style={{ fontWeight: 700, color: 'var(--text-accent)', fontFamily: 'var(--font-mono)' }}>
              {completed.length} / {subjectItems.length} ({Math.round((completed.length / subjectItems.length) * 100)}%)
            </span>
          </div>
          <div style={{ background: 'var(--bg-surface-elevated)', borderRadius: '999px', height: '7px', overflow: 'hidden' }}>
            <div
              style={{
                width: `${(completed.length / subjectItems.length) * 100}%`,
                background: 'linear-gradient(90deg, #6366f1, #06b6d4)',
                height: '7px',
                borderRadius: '999px',
                transition: 'width 0.35s ease'
              }}
            />
          </div>
        </div>
      )}

      {/* Milestone List */}
      {subjectItems.length === 0 ? (
        <div className="bento-card" style={{ textAlign: 'center', padding: '3rem 1.5rem' }}>
          <div style={{ fontSize: '2.5rem', marginBottom: '0.75rem' }}>🗺️</div>
          <h3 style={{ color: 'var(--text-main)', marginBottom: '0.4rem' }}>No Study Schedule Yet</h3>
          <p style={{ color: 'var(--text-muted)', maxWidth: '420px', margin: '0 auto 1.25rem auto', fontSize: '0.875rem' }}>
            Pick a subject or search a topic in the top bar to generate your personalized study plan.
          </p>
          <button className="btn-primary btn-sm" onClick={() => navigate('/subjects')}>
            Browse Subjects →
          </button>
        </div>
      ) : displayedItems.length === 0 ? (
        <div className="bento-card" style={{ textAlign: 'center', padding: '3rem 1.5rem' }}>
          <div style={{ fontSize: '2.25rem', marginBottom: '0.6rem' }}>{filter === 'pending' ? '🎉' : '📂'}</div>
          <h3 style={{ color: 'var(--text-main)', marginBottom: '0.4rem' }}>
            {filter === 'pending' ? 'All Milestones Completed!' : 'No Completed Milestones Yet'}
          </h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', marginBottom: '1.25rem' }}>
            {filter === 'pending'
              ? 'View your detailed progress telemetry or start a new subject.'
              : 'Complete pending items to track your progress here.'}
          </p>
          {filter === 'pending' && (
            <button className="btn-primary btn-sm" onClick={() => navigate('/progress')}>
              View Progress Report →
            </button>
          )}
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          {displayedItems.map((item, idx) => {
            const isCompleted = item.status === 'completed'
            const cfg = RESOURCE_CONFIG[item.resource_type] || {
              icon: '📖',
              label: item.resource_type,
              badge: 'Module',
              color: 'var(--bg-surface-elevated)',
              text: 'var(--text-main)',
            }

            return (
              <div
                key={item.id}
                style={{
                  background: 'var(--bg-surface)',
                  border: '1px solid var(--border-card)',
                  borderLeft: `4px solid ${isCompleted ? 'var(--accent-emerald)' : 'var(--primary)'}`,
                  borderRadius: '12px',
                  padding: '1rem 1.25rem',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '1rem',
                  opacity: isCompleted ? 0.78 : 1
                }}
              >
                <div style={{
                  background: cfg.color,
                  borderRadius: '10px',
                  width: '44px',
                  height: '44px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                  fontSize: '1.35rem'
                }}>
                  {cfg.icon}
                </div>

                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', marginBottom: '0.2rem', flexWrap: 'wrap' }}>
                    {item.subject_name && (
                      <span style={{
                        fontSize: '0.68rem',
                        background: 'rgba(6, 182, 212, 0.12)',
                        color: 'var(--text-cyan)',
                        borderRadius: '5px',
                        padding: '0.1rem 0.45rem',
                        fontWeight: 700
                      }}>
                        {item.subject_name}
                      </span>
                    )}
                    <span style={{ fontSize: '0.7rem', color: cfg.text, fontWeight: 700, textTransform: 'uppercase' }}>
                      {cfg.badge}
                    </span>
                    {isCompleted && (
                      <span style={{ fontSize: '0.7rem', color: 'var(--text-emerald)', fontWeight: 700 }}>
                        ✓ Done
                      </span>
                    )}
                  </div>
                  <div style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--text-main)' }}>
                    {item.topic_name}
                  </div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{cfg.label}</div>
                </div>

                {/* Single clean CTA + toggle */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.55rem', flexShrink: 0 }}>
                  <button
                    className={isCompleted ? 'btn-secondary btn-sm' : 'btn-primary btn-sm'}
                    disabled={completing === item.id}
                    onClick={() => handleLaunchItem(item)}
                  >
                    {item.resource_type === 'video'
                      ? (isCompleted ? 'Rewatch' : 'Watch Video')
                      : item.resource_type === 'pdf'
                        ? (isCompleted ? 'Review Notes' : 'Read Notes')
                        : item.resource_type === 'tutor_chat'
                          ? 'Open Coach'
                          : 'Take Quiz'}
                  </button>

                  {!isCompleted && (
                    <button
                      onClick={() => handleMarkItemDone(item.id)}
                      disabled={completing === item.id}
                      title="Mark completed"
                      style={{
                        background: 'var(--bg-surface-elevated)',
                        border: '1px solid var(--border-card)',
                        borderRadius: '8px',
                        color: 'var(--text-muted)',
                        width: '32px',
                        height: '32px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '0.85rem'
                      }}
                    >
                      {completing === item.id ? '…' : '✓'}
                    </button>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* Video Lecture Modal */}
      {activeVideoItem && (() => {
        const videoRef = activeVideoItem.resource_ref || `https://www.youtube.com/results?search_query=${encodeURIComponent(activeVideoItem.topic_name + ' lecture')}`
        const embedUrl = getYouTubeEmbed(videoRef)

        return (
          <div
            style={{
              position: 'fixed',
              inset: 0,
              background: 'rgba(0, 0, 0, 0.72)',
              backdropFilter: 'blur(6px)',
              zIndex: 999,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '1.25rem'
            }}
            onClick={() => setActiveVideoItem(null)}
          >
            <div
              style={{
                background: 'var(--bg-modal)',
                border: '1px solid var(--border-card)',
                borderRadius: '16px',
                maxWidth: '760px',
                width: '100%',
                maxHeight: '90vh',
                overflowY: 'auto',
                padding: '1.5rem',
                boxShadow: 'var(--shadow-hover)'
              }}
              onClick={e => e.stopPropagation()}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1rem' }}>
                <div>
                  <span style={{ fontSize: '0.72rem', fontWeight: 700, color: '#ef4444', textTransform: 'uppercase' }}>
                    Video Lecture • {activeVideoItem.subject_name || 'Course'}
                  </span>
                  <h3 style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-main)', marginTop: '0.2rem' }}>
                    {activeVideoItem.topic_name}
                  </h3>
                </div>
                <button
                  onClick={() => setActiveVideoItem(null)}
                  style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)', fontSize: '1.3rem', cursor: 'pointer' }}
                >
                  ✕
                </button>
              </div>

              <div style={{ marginBottom: '1.25rem', borderRadius: '12px', overflow: 'hidden', background: '#000', border: '1px solid var(--border-card)' }}>
                {embedUrl ? (
                  <iframe
                    width="100%"
                    height="380"
                    src={embedUrl}
                    title={activeVideoItem.topic_name}
                    frameBorder="0"
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                    allowFullScreen
                    style={{ display: 'block' }}
                  />
                ) : (
                  <div style={{ padding: '3rem 1.5rem', textAlign: 'center', background: 'var(--bg-surface-elevated)' }}>
                    <div style={{ fontSize: '2.5rem', marginBottom: '0.6rem' }}>🎬</div>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', marginBottom: '1rem' }}>
                      Open the lecture stream on YouTube to watch.
                    </p>
                    <a href={videoRef} target="_blank" rel="noreferrer" className="btn-primary btn-sm">
                      Open Video on YouTube ↗
                    </a>
                  </div>
                )}
              </div>

              <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center' }}>
                <a href={videoRef} target="_blank" rel="noreferrer" style={{ color: 'var(--text-muted)', fontSize: '0.8rem', textDecoration: 'underline' }}>
                  Open in YouTube ↗
                </a>

                <div style={{ display: 'flex', gap: '0.65rem' }}>
                  <button
                    className="btn-secondary btn-sm"
                    onClick={() => {
                      const tid = activeVideoItem.topic_id
                      const sid = activeVideoItem.id
                      const tname = activeVideoItem.topic_name
                      setActiveVideoItem(null)
                      navigate(`/tutor?topic_id=${tid}&schedule_id=${sid}&prompt=${encodeURIComponent(`I watched the video on ${tname}. Summarize key points and quiz me.`)}`)
                    }}
                  >
                    Ask AI Coach
                  </button>

                  {activeVideoItem.status !== 'completed' && (
                    <button
                      className="btn-primary btn-sm"
                      onClick={async () => {
                        const id = activeVideoItem.id
                        setActiveVideoItem(null)
                        await handleMarkItemDone(id)
                      }}
                    >
                      Mark Watched & Proceed ✓
                    </button>
                  )}
                </div>
              </div>
            </div>
          </div>
        )
      })()}

      {/* Study Notes Modal */}
      {activeNoteItem && (() => {
        const note = getStudyNotesForTopic(activeNoteItem.topic_name, activeNoteItem.subject_name)
        const overviewText = note.overview || note.summary || 'Core concept overview.'
        const concepts = Array.isArray(note.keyConcepts)
          ? note.keyConcepts
          : (Array.isArray(note.principles) ? note.principles.map((p, i) => ({ heading: `Principle ${i + 1}`, body: p })) : [])
        const code = note.codeExample?.code || note.codeSnippet || null
        const takeaways = Array.isArray(note.takeaways) ? note.takeaways : []
        const links = Array.isArray(note.externalLinks) ? note.externalLinks : []

        return (
          <div
            style={{
              position: 'fixed',
              inset: 0,
              background: 'rgba(0, 0, 0, 0.72)',
              backdropFilter: 'blur(6px)',
              zIndex: 999,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '1.25rem'
            }}
            onClick={() => setActiveNoteItem(null)}
          >
            <div
              style={{
                background: 'var(--bg-modal)',
                border: '1px solid var(--border-card)',
                borderRadius: '16px',
                maxWidth: '800px',
                width: '100%',
                maxHeight: '88vh',
                display: 'flex',
                flexDirection: 'column',
                overflow: 'hidden',
                boxShadow: 'var(--shadow-hover)'
              }}
              onClick={e => e.stopPropagation()}
            >
              <div style={{
                padding: '1.25rem 1.5rem',
                borderBottom: '1px solid var(--border-subtle)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start'
              }}>
                <div>
                  <span style={{ fontSize: '0.72rem', textTransform: 'uppercase', color: 'var(--text-accent)', fontWeight: 700 }}>
                    Study Guide {note.readTime ? `• ${note.readTime}` : ''}
                  </span>
                  <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-main)', marginTop: '0.2rem' }}>
                    {note.title || activeNoteItem.topic_name}
                  </h3>
                </div>
                <button
                  onClick={() => setActiveNoteItem(null)}
                  style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)', fontSize: '1.3rem', cursor: 'pointer' }}
                >
                  ✕
                </button>
              </div>

              <div style={{ padding: '1.5rem', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '1.25rem', fontSize: '0.9rem', lineHeight: 1.6 }}>
                <div style={{ background: 'var(--bg-surface-elevated)', padding: '1rem 1.25rem', borderRadius: '10px', borderLeft: '4px solid var(--primary)' }}>
                  <div style={{ fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-accent)', marginBottom: '0.35rem', textTransform: 'uppercase' }}>
                    Overview
                  </div>
                  <div style={{ color: 'var(--text-main)' }}>{overviewText}</div>
                </div>

                {concepts.length > 0 && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
                    <h4 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>Key Concepts</h4>
                    {concepts.map((kc, idx) => (
                      <div key={idx} style={{ background: 'var(--bg-surface-elevated)', border: '1px solid var(--border-subtle)', borderRadius: '10px', padding: '0.85rem 1rem' }}>
                        <h5 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-accent)', margin: '0 0 0.35rem 0' }}>
                          {kc.heading}
                        </h5>
                        <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', whiteSpace: 'pre-line' }}>
                          {kc.body}
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                {code && (
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
                      <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                        {note.codeExample?.title || 'Code Pattern'}
                      </h4>
                      <button
                        onClick={() => copyCodeToClipboard(code)}
                        className="btn-ghost btn-sm"
                        style={{ padding: '0.2rem 0.6rem', fontSize: '0.75rem' }}
                      >
                        {copiedCode ? '✓ Copied' : 'Copy Code'}
                      </button>
                    </div>
                    <pre style={{
                      background: 'var(--bg-code)',
                      border: '1px solid var(--border-card)',
                      borderRadius: '10px',
                      padding: '1rem',
                      overflowX: 'auto',
                      fontFamily: 'var(--font-mono)',
                      fontSize: '0.8rem',
                      color: '#e2e8f0',
                      margin: 0
                    }}>
                      <code>{code}</code>
                    </pre>
                  </div>
                )}

                {takeaways.length > 0 && (
                  <div>
                    <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.4rem' }}>Key Takeaways</h4>
                    <ul style={{ paddingLeft: '1.25rem', margin: 0, display: 'flex', flexDirection: 'column', gap: '0.35rem', color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
                      {takeaways.map((t, tIdx) => (
                        <li key={tIdx}>{t}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {links.length > 0 && (
                  <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                    {links.map((link, idx) => (
                      <a
                        key={idx}
                        href={link.url}
                        target="_blank"
                        rel="noreferrer"
                        style={{
                          fontSize: '0.775rem',
                          color: 'var(--text-cyan)',
                          background: 'var(--bg-surface-elevated)',
                          border: '1px solid var(--border-subtle)',
                          borderRadius: '6px',
                          padding: '0.25rem 0.6rem'
                        }}
                      >
                        ↗ {link.label}
                      </a>
                    ))}
                  </div>
                )}
              </div>

              <div style={{
                padding: '1rem 1.5rem',
                borderTop: '1px solid var(--border-subtle)',
                background: 'var(--bg-surface-elevated)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                gap: '0.75rem'
              }}>
                <button
                  className="btn-secondary btn-sm"
                  onClick={() => {
                    const tid = activeNoteItem.topic_id
                    const sid = activeNoteItem.id
                    const tname = activeNoteItem.topic_name
                    setActiveNoteItem(null)
                    navigate(`/tutor?topic_id=${tid}&schedule_id=${sid}&prompt=${encodeURIComponent(`I studied the notes for ${tname}. Please test my understanding.`)}`)
                  }}
                >
                  Discuss with AI Coach 🤖
                </button>
                {activeNoteItem.status !== 'completed' && (
                  <button
                    className="btn-primary btn-sm"
                    onClick={async () => {
                      const itemId = activeNoteItem.id
                      setActiveNoteItem(null)
                      await handleMarkItemDone(itemId)
                    }}
                  >
                    Mark Completed ✓
                  </button>
                )}
              </div>
            </div>
          </div>
        )
      })()}
    </div>
  )
}
