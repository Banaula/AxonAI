import { useState, useEffect } from 'react'
import { useLayout } from '../context/LayoutContext'
import TopicLaunchpadModal from './TopicLaunchpadModal'

export default function TopBar() {
  const { sidebarCollapsed, toggleSidebar, theme, toggleTheme } = useLayout()
  const [seconds, setSeconds] = useState(() => {
    const durMins = Number(localStorage.getItem('axonai_focus_duration')) || 25
    return durMins * 60
  })
  const [isActive, setIsActive] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const [activeQuery, setActiveQuery] = useState(null)

  useEffect(() => {
    let interval = null
    if (isActive && seconds > 0) {
      interval = setInterval(() => setSeconds(s => s - 1), 1000)
    } else if (seconds === 0) {
      setIsActive(false)
      const durMins = Number(localStorage.getItem('axonai_focus_duration')) || 25
      setSeconds(durMins * 60)
    }
    return () => clearInterval(interval)
  }, [isActive, seconds])

  const formatTime = (secs) => {
    const m = Math.floor(secs / 60)
    const s = secs % 60
    return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`
  }

  const handleTriggerSearch = () => {
    if (searchTerm.trim()) {
      setActiveQuery(searchTerm.trim())
      setSearchTerm('')
    }
  }

  const handleSearchKeyDown = (e) => {
    if (e.key === 'Enter') {
      handleTriggerSearch()
    }
  }

  return (
    <>
      <header className="app-topbar">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flex: 1 }}>
          <button
            onClick={toggleSidebar}
            title={sidebarCollapsed ? 'Expand Navigation' : 'Focus Mode (Collapse Sidebar)'}
            style={{
              background: sidebarCollapsed ? 'rgba(99, 102, 241, 0.16)' : 'var(--bg-surface)',
              border: '1px solid var(--border-card)',
              color: sidebarCollapsed ? 'var(--text-accent)' : 'var(--text-muted)',
              borderRadius: '8px',
              padding: '0.4rem 0.65rem',
              cursor: 'pointer',
              fontSize: '0.8rem',
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: '0.35rem',
              flexShrink: 0
            }}
          >
            <span>{sidebarCollapsed ? '📖' : '☰'}</span>
            <span>{sidebarCollapsed ? 'Menu' : 'Focus'}</span>
          </button>

          <div className="topbar-search-box" style={{ flex: 1, maxWidth: '400px' }}>
            <span>🔍</span>
            <input
              type="text"
              className="topbar-search-input"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              onKeyDown={handleSearchKeyDown}
              placeholder="Search any topic (e.g. Python, DBMS, OS)..."
            />
            <span
              className="topbar-search-shortcut"
              onClick={handleTriggerSearch}
              style={{ cursor: 'pointer' }}
              title="Launch topic study flow"
            >
              ↵
            </span>
          </div>
        </div>

        <div className="topbar-controls">
          <div
            className="study-timer-pill"
            onClick={() => setIsActive(a => !a)}
            style={{ cursor: 'pointer' }}
            title={isActive ? 'Pause focus timer' : 'Start focus timer'}
          >
            <span>⏱️</span>
            <span>{formatTime(seconds)}</span>
            <span style={{ fontSize: '0.65rem', opacity: 0.75 }}>
              {isActive ? 'PAUSE' : 'FOCUS'}
            </span>
          </div>

          <button
            onClick={toggleTheme}
            title={theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
            style={{
              background: 'var(--bg-surface)',
              border: '1px solid var(--border-card)',
              color: 'var(--text-main)',
              borderRadius: '999px',
              padding: '0.32rem 0.7rem',
              cursor: 'pointer',
              fontSize: '0.78rem',
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: '0.35rem',
              transition: 'all 0.15s ease'
            }}
          >
            <span>{theme === 'dark' ? '☀️' : '🌙'}</span>
            <span>{theme === 'dark' ? 'Light' : 'Dark'}</span>
          </button>
        </div>
      </header>

      {activeQuery && (
        <TopicLaunchpadModal
          query={activeQuery}
          onClose={() => setActiveQuery(null)}
        />
      )}
    </>
  )
}
