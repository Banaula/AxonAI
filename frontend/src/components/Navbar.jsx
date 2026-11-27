import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Navbar() {
  const { isAuth, user, logout } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const navItems = [
    { label: 'Dashboard', path: '/dashboard' },
    { label: 'Subjects', path: '/subjects' },
    { label: 'Schedule', path: '/schedule' },
    { label: 'AI Tutor', path: '/tutor' },
    { label: 'Progress', path: '/progress' },
  ]

  const displayName = user?.name || user?.full_name || 'Engineering Student'
  const initials = displayName
    .split(' ')
    .map(n => n[0])
    .slice(0, 2)
    .join('')
    .toUpperCase()

  return (
    <nav className="navbar">
      <div className="nav-brand-container">
        <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
          <div className="nav-brand-logo">⚡</div>
          <span className="nav-brand-text">
            AxonAI
            <span className="nav-badge-pill">Enterprise</span>
          </span>
        </Link>
      </div>

      {isAuth && (
        <>
          <div className="nav-links">
            {navItems.map(item => (
              <Link
                key={item.path}
                to={item.path}
                className={location.pathname === item.path ? 'active' : ''}
              >
                {item.label}
              </Link>
            ))}
          </div>

          <div className="nav-user-panel">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <div className="nav-user-avatar">{initials}</div>
              <span className="nav-user-name">{displayName}</span>
            </div>
            <button onClick={handleLogout} className="btn-ghost" title="Sign out">
              Logout ↗
            </button>
          </div>
        </>
      )}

      {!isAuth && (
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <Link to="/login" className="btn-ghost">Sign In</Link>
          <Link to="/register" className="btn-primary btn-sm">Get Started</Link>
        </div>
      )}
    </nav>
  )
}
