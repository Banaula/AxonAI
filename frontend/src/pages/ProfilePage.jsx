import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useLayout } from '../context/LayoutContext'
import { updateProfile } from '../api/auth'
import { resume } from '../api/student'
import LoadingSpinner from '../components/LoadingSpinner'

export default function ProfilePage() {
  const { user, setUser, logout } = useAuth()
  const { theme, setTheme } = useLayout()
  const navigate = useNavigate()

  const [name, setName] = useState(user?.name || user?.full_name || '')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [savingProfile, setSavingProfile] = useState(false)
  const [profileNotice, setProfileNotice] = useState(null)
  const [profileError, setProfileError] = useState(null)

  const [dailyPace, setDailyPace] = useState(() => Number(localStorage.getItem('axonai_daily_pace')) || 2)
  const [focusDuration, setFocusDuration] = useState(() => Number(localStorage.getItem('axonai_focus_duration')) || 25)
  const [coachDepth, setCoachDepth] = useState(() => localStorage.getItem('axonai_coach_depth') || 'reasoning')

  const [activeTracks, setActiveTracks] = useState([])
  const [loadingTracks, setLoadingTracks] = useState(true)
  const [dataNotice, setDataNotice] = useState(null)

  useEffect(() => {
    resume()
      .then(res => setActiveTracks(res.data?.active_tracks || []))
      .catch(() => {})
      .finally(() => setLoadingTracks(false))
  }, [])

  const handleSaveProfile = async (e) => {
    e.preventDefault()
    setProfileNotice(null)
    setProfileError(null)

    if (!name.trim()) {
      setProfileError('Name cannot be empty.')
      return
    }
    if (password && password !== confirmPassword) {
      setProfileError('Passwords do not match.')
      return
    }
    if (password && password.length < 6) {
      setProfileError('Password must be at least 6 characters.')
      return
    }

    setSavingProfile(true)
    try {
      const payload = { name: name.trim() }
      if (password) payload.password = password

      const res = await updateProfile(payload)
      setUser(res.data)
      localStorage.setItem('axonai_user', JSON.stringify(res.data))
      setPassword('')
      setConfirmPassword('')
      setProfileNotice('Profile saved.')
      setTimeout(() => setProfileNotice(null), 3000)
    } catch (err) {
      setProfileError(err.response?.data?.detail || 'Failed to update profile.')
    } finally {
      setSavingProfile(false)
    }
  }

  const handleSavePreferences = (pace, dur, depth) => {
    setDailyPace(pace)
    setFocusDuration(dur)
    setCoachDepth(depth)
    localStorage.setItem('axonai_daily_pace', pace.toString())
    localStorage.setItem('axonai_focus_duration', dur.toString())
    localStorage.setItem('axonai_coach_depth', depth)
    setDataNotice('Preferences saved.')
    setTimeout(() => setDataNotice(null), 2500)
  }

  const handleClearChatHistory = () => {
    if (window.confirm('Clear all AI Coach conversation history?')) {
      localStorage.removeItem('axonai_tutor_sessions')
      sessionStorage.removeItem('axonai_chat_history')
      setDataNotice('Chat history cleared.')
      setTimeout(() => setDataNotice(null), 2500)
    }
  }

  const handleExportData = () => {
    const data = {
      user: { id: user?.id, email: user?.email, name: user?.name, role: user?.role },
      active_tracks: activeTracks,
      preferences: { dailyPace, focusDuration, coachDepth, theme },
      exported_at: new Date().toISOString()
    }
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `axonai_profile_${user?.id || 'learner'}.json`
    a.click()
    URL.revokeObjectURL(url)
  }

  const displayName = user?.name || user?.full_name || 'Learner'
  const initials = displayName.split(' ').map(n => n[0]).slice(0, 2).join('').toUpperCase()

  return (
    <div className="dashboard-wrapper" style={{ maxWidth: '940px' }}>
      <div style={{ marginBottom: '1.5rem' }}>
        <h1 className="dashboard-title">Profile & Settings</h1>
        <p className="dashboard-subtitle">Manage your account, appearance, and study preferences.</p>
      </div>

      {dataNotice && (
        <div style={{ padding: '0.65rem 1rem', background: 'rgba(16, 185, 129, 0.14)', border: '1px solid var(--accent-emerald)', borderRadius: '10px', color: 'var(--text-emerald)', fontSize: '0.85rem', fontWeight: 600, marginBottom: '1.25rem' }}>
          ✓ {dataNotice}
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '1.25rem', marginBottom: '1.5rem' }}>
        {/* Account Card */}
        <div className="bento-card" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.9rem', marginBottom: '1.25rem' }}>
            <div style={{
              width: '54px',
              height: '54px',
              borderRadius: '14px',
              background: 'linear-gradient(135deg, #6366f1 0%, #06b6d4 100%)',
              color: '#ffffff',
              fontSize: '1.3rem',
              fontWeight: 800,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              {initials}
            </div>
            <div>
              <h3 style={{ fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>{displayName}</h3>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{user?.email}</div>
            </div>
          </div>

          <form onSubmit={handleSaveProfile} style={{ display: 'flex', flexDirection: 'column', gap: '0.95rem' }}>
            <div className="form-group" style={{ marginBottom: 0 }}>
              <label>Display Name</label>
              <input
                type="text"
                value={name}
                onChange={e => setName(e.target.value)}
                required
              />
            </div>

            <div className="form-group" style={{ marginBottom: 0 }}>
              <label>New Password (Optional)</label>
              <input
                type="password"
                value={password}
                onChange={e => setPassword(e.target.value)}
                placeholder="Min 6 characters"
              />
            </div>

            {password && (
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label>Confirm Password</label>
                <input
                  type="password"
                  value={confirmPassword}
                  onChange={e => setConfirmPassword(e.target.value)}
                  placeholder="Re-enter new password"
                />
              </div>
            )}

            {profileError && <div style={{ fontSize: '0.8rem', color: 'var(--accent-rose)' }}>{profileError}</div>}
            {profileNotice && <div style={{ fontSize: '0.8rem', color: 'var(--text-emerald)' }}>✓ {profileNotice}</div>}

            <button type="submit" disabled={savingProfile} className="btn-primary btn-sm" style={{ marginTop: '0.25rem' }}>
              {savingProfile ? 'Saving...' : 'Save Account Changes'}
            </button>
          </form>
        </div>

        {/* Appearance & Study Preferences Card */}
        <div className="bento-card" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.15rem' }}>
          {/* Theme Mode Selector */}
          <div>
            <label style={{ display: 'block', fontSize: '0.825rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.45rem' }}>
              Theme Appearance
            </label>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
              {[
                { id: 'dark', label: '🌙 Dark Mode' },
                { id: 'light', label: '☀️ Light Mode' }
              ].map(opt => (
                <button
                  key={opt.id}
                  type="button"
                  onClick={() => setTheme(opt.id)}
                  style={{
                    padding: '0.55rem',
                    borderRadius: '8px',
                    background: theme === opt.id ? 'var(--primary)' : 'var(--bg-surface-elevated)',
                    color: theme === opt.id ? '#ffffff' : 'var(--text-main)',
                    border: theme === opt.id ? '1px solid var(--primary)' : '1px solid var(--border-subtle)',
                    fontWeight: 600,
                    fontSize: '0.825rem',
                    cursor: 'pointer'
                  }}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </div>

          {/* Daily Pace */}
          <div>
            <label style={{ display: 'block', fontSize: '0.825rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.4rem' }}>
              Daily Target: <span style={{ color: 'var(--text-accent)' }}>{dailyPace} Topics/Day</span>
            </label>
            <div style={{ display: 'flex', gap: '0.45rem' }}>
              {[1, 2, 3, 4, 5].map(p => (
                <button
                  key={p}
                  type="button"
                  onClick={() => handleSavePreferences(p, focusDuration, coachDepth)}
                  style={{
                    flex: 1,
                    padding: '0.45rem 0',
                    borderRadius: '8px',
                    background: dailyPace === p ? 'var(--primary)' : 'var(--bg-surface-elevated)',
                    color: dailyPace === p ? '#ffffff' : 'var(--text-muted)',
                    border: '1px solid var(--border-subtle)',
                    fontWeight: 700,
                    fontSize: '0.8rem',
                    cursor: 'pointer'
                  }}
                >
                  {p}
                </button>
              ))}
            </div>
          </div>

          {/* Focus Timer */}
          <div>
            <label style={{ display: 'block', fontSize: '0.825rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.4rem' }}>
              Focus Timer: <span style={{ color: 'var(--text-cyan)' }}>{focusDuration} min</span>
            </label>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.45rem' }}>
              {[15, 25, 45, 60].map(m => (
                <button
                  key={m}
                  type="button"
                  onClick={() => handleSavePreferences(dailyPace, m, coachDepth)}
                  style={{
                    padding: '0.45rem 0',
                    borderRadius: '8px',
                    background: focusDuration === m ? 'var(--primary)' : 'var(--bg-surface-elevated)',
                    color: focusDuration === m ? '#ffffff' : 'var(--text-muted)',
                    border: '1px solid var(--border-subtle)',
                    fontWeight: 700,
                    fontSize: '0.8rem',
                    cursor: 'pointer'
                  }}
                >
                  {m}m
                </button>
              ))}
            </div>
          </div>

          {/* AI Coach Mode */}
          <div>
            <label style={{ display: 'block', fontSize: '0.825rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.4rem' }}>
              AI Coach Depth
            </label>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.45rem' }}>
              {[
                { id: 'overview', label: 'Overview' },
                { id: 'reasoning', label: 'Balanced' },
                { id: 'deep_dive', label: 'Deep Dive' }
              ].map(m => (
                <button
                  key={m.id}
                  type="button"
                  onClick={() => handleSavePreferences(dailyPace, focusDuration, m.id)}
                  style={{
                    padding: '0.45rem 0',
                    borderRadius: '8px',
                    background: coachDepth === m.id ? 'var(--primary)' : 'var(--bg-surface-elevated)',
                    color: coachDepth === m.id ? '#ffffff' : 'var(--text-muted)',
                    border: '1px solid var(--border-subtle)',
                    fontWeight: 600,
                    fontSize: '0.78rem',
                    cursor: 'pointer'
                  }}
                >
                  {m.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Active Enrolled Tracks */}
      <div className="bento-card" style={{ padding: '1.35rem', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
            Enrolled Tracks ({activeTracks.length})
          </h3>
          <button
            onClick={() => navigate('/schedule')}
            style={{ background: 'transparent', border: 'none', color: 'var(--text-accent)', fontSize: '0.825rem', fontWeight: 600, cursor: 'pointer' }}
          >
            View Schedule →
          </button>
        </div>

        {loadingTracks ? (
          <LoadingSpinner label="Loading tracks..." />
        ) : activeTracks.length === 0 ? (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', margin: 0 }}>No tracks started yet.</p>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '0.85rem' }}>
            {activeTracks.map(t => (
              <div
                key={t.subject_id}
                style={{
                  background: 'var(--bg-surface-elevated)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: '10px',
                  padding: '0.9rem 1rem',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  gap: '0.75rem'
                }}
              >
                <div style={{ minWidth: 0 }}>
                  <div style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)' }}>{t.subject_name}</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{t.progress_percentage}% complete</div>
                </div>
                <button className="btn-secondary btn-sm" onClick={() => navigate(`/schedule?subject_id=${t.subject_id}`)}>
                  Open
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Data Controls */}
      <div className="bento-card" style={{ padding: '1.25rem', display: 'flex', gap: '0.75rem', flexWrap: 'wrap', alignItems: 'center' }}>
        <button onClick={handleClearChatHistory} className="btn-secondary btn-sm" style={{ color: 'var(--accent-rose)' }}>
          🗑️ Clear Chat History
        </button>
        <button onClick={handleExportData} className="btn-secondary btn-sm">
          📥 Export Data
        </button>
        {user?.role === 'admin' && (
          <button onClick={() => navigate('/admin')} className="btn-secondary btn-sm">
            🛡️ Admin Console
          </button>
        )}
        <button
          onClick={() => { logout(); navigate('/login') }}
          className="btn-ghost btn-sm"
          style={{ marginLeft: 'auto' }}
        >
          🚪 Sign Out
        </button>
      </div>
    </div>
  )
}
