import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useLayout } from '../context/LayoutContext'

export default function Sidebar() {
  const { user, logout } = useAuth()
  const { sidebarCollapsed, toggleSidebar } = useLayout()
  const location = useLocation()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const navItems = [
    { label: 'Dashboard', path: '/dashboard', icon: '🏠', badge: null },
    { label: 'Subjects', path: '/subjects', icon: '📚', badge: null },
    { label: 'Study Schedule', path: '/schedule', icon: '🗺️', badge: null },
    { label: 'AI Coach', path: '/tutor', icon: '⚡', badge: null },
    { label: 'PDF Notes', path: '/documents', icon: '📄', badge: null },
    { label: 'Progress', path: '/progress', icon: '📊', badge: null },
    { label: 'Settings', path: '/settings', icon: '⚙️', badge: null },
    ...(user?.role === 'admin' ? [{ label: 'Admin', path: '/admin', icon: '🛡️', badge: null }] : []),
  ]

  const displayName = user?.name || user?.full_name || 'Learner'
  const initials = displayName
    .split(' ')
    .map(n => n[0])
    .slice(0, 2)
    .join('')
    .toUpperCase()

  return (
    <aside className={`app-sidebar ${sidebarCollapsed ? 'collapsed' : ''}`}>
      <div className="sidebar-brand" style={{ display: 'flex', alignItems: 'center', justifyContent: sidebarCollapsed ? 'center' : 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
          <div className="brand-icon">⚡</div>
          {!sidebarCollapsed && (
            <div className="brand-title">
              AxonAI
              <span className="brand-edition-tag">PRO</span>
            </div>
          )}
        </div>
        <button
          onClick={toggleSidebar}
          className="sidebar-collapse-toggle-btn"
          title={sidebarCollapsed ? "Expand Navigation" : "Collapse for Focus Mode"}
          style={{
            background: 'transparent',
            border: 'none',
            color: 'var(--text-muted)',
            cursor: 'pointer',
            fontSize: '0.9rem',
            padding: '0.35rem',
            borderRadius: '6px'
          }}
        >
          {sidebarCollapsed ? '→' : '←'}
        </button>
      </div>

      <nav className="sidebar-nav">
        {!sidebarCollapsed && <span className="sidebar-section-label">Core Engine</span>}
        {navItems.map(item => {
          const isActive = location.pathname === item.path || (item.path !== '/dashboard' && location.pathname.startsWith(item.path))
          return (
            <Link
              key={item.path}
              to={item.path}
              title={sidebarCollapsed ? item.label : undefined}
              className={`nav-item ${isActive ? 'active' : ''}`}
            >
              <span className="nav-item-icon">{item.icon}</span>
              {!sidebarCollapsed && <span>{item.label}</span>}
              {!sidebarCollapsed && item.badge && <span className="nav-item-badge">{item.badge}</span>}
            </Link>
          )
        })}
      </nav>

      <div className="sidebar-footer">
        <Link to="/settings" className="student-card" style={{ textDecoration: 'none', color: 'inherit', justifyContent: sidebarCollapsed ? 'center' : 'space-between', cursor: 'pointer' }} title="View Profile & Settings">
          <div className="student-avatar">{initials}</div>
          {!sidebarCollapsed && (
            <div className="student-info">
              <div className="student-name" title={displayName}>{displayName}</div>
              <div className="student-role">{user?.role === 'admin' ? 'Administrator' : 'Student / Learner'}</div>
            </div>
          )}
          {!sidebarCollapsed && (
            <button
              onClick={(e) => {
                e.preventDefault()
                e.stopPropagation()
                handleLogout()
              }}
              className="sidebar-logout-btn"
              title="Sign Out"
            >
              <span style={{ fontSize: '1.1rem' }}>🚪</span>
            </button>
          )}
        </Link>
      </div>
    </aside>
  )
}
