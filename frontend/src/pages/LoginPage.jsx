import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useLayout } from '../context/LayoutContext'

export default function LoginPage() {
  const { login, isAuth, loadingAuth } = useAuth()
  const { theme, toggleTheme } = useLayout()
  const navigate = useNavigate()
  const [form, setForm] = useState({ email: '', password: '' })
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (isAuth && !loadingAuth) {
      navigate('/dashboard', { replace: true })
    }
  }, [isAuth, loadingAuth, navigate])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      await login(form.email, form.password)
      navigate('/dashboard')
    } catch (err) {
      if (err.response?.status === 405) {
        setError('Login endpoint rejected request method (405). Verify backend is running on port 8000.')
      } else if (!err.response) {
        setError('Cannot connect to AxonAI backend. Please check that the server is running on port 8000.')
      } else {
        const detail = err.response?.data?.detail
        if (Array.isArray(detail)) {
          setError(detail.map(d => d.msg || JSON.stringify(d)).join(', '))
        } else if (typeof detail === 'object' && detail !== null) {
          setError(JSON.stringify(detail))
        } else {
          setError(detail || 'Invalid credentials. Please verify email and password.')
        }
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-split-wrapper" style={{ position: 'relative' }}>
      <button
        onClick={toggleTheme}
        style={{
          position: 'absolute',
          top: '1rem',
          right: '1rem',
          zIndex: 20,
          background: 'var(--bg-surface)',
          border: '1px solid var(--border-card)',
          color: 'var(--text-main)',
          borderRadius: '999px',
          padding: '0.35rem 0.75rem',
          cursor: 'pointer',
          fontSize: '0.78rem',
          fontWeight: 600
        }}
      >
        {theme === 'dark' ? '☀️ Light' : '🌙 Dark'}
      </button>

      {/* Left Showcase Panel */}
      <div className="auth-hero-panel">
        <div>
          <span className="hero-welcome-badge">⚡ AxonAI Platform</span>

          <h1 className="auth-hero-title">
            Adaptive Learning <br />
            <span className="auth-hero-gradient-text">Built for Mastery.</span>
          </h1>

          <p style={{ color: 'var(--text-muted)', fontSize: '1rem', lineHeight: '1.6', maxWidth: '480px', marginBottom: '2rem' }}>
            Diagnose knowledge gaps, follow structured prerequisite plans, and study with an interactive AI coach.
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', maxWidth: '460px' }}>
            {[
              { icon: '🎯', title: 'Adaptive Study Paths', desc: 'Prerequisite-ordered milestones tailored to your quiz results.' },
              { icon: '🤖', title: 'Socratic AI Coach', desc: 'Clear explanations grounded in notes, textbooks, and uploaded PDFs.' },
              { icon: '📈', title: 'Dynamic Progress Tracking', desc: 'Adapts difficulty and review suggestions as you improve.' }
            ].map((item, idx) => (
              <div key={idx} style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.85rem',
                padding: '0.9rem 1.1rem',
                background: 'var(--bg-surface)',
                border: '1px solid var(--border-subtle)',
                borderRadius: '12px'
              }}>
                <span style={{ fontSize: '1.35rem' }}>{item.icon}</span>
                <div>
                  <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.1rem' }}>{item.title}</h4>
                  <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', margin: 0 }}>{item.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div style={{ fontSize: '0.8rem', color: 'var(--text-subtle)' }}>
          AxonAI Adaptive Learning Platform
        </div>
      </div>

      {/* Right Form Panel */}
      <div className="auth-form-panel">
        <div className="auth-form-box">
          <div style={{ marginBottom: '1.75rem' }}>
            <h2 style={{ fontSize: '1.65rem', fontWeight: 800, color: 'var(--text-main)', marginBottom: '0.35rem' }}>
              Sign In
            </h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
              Continue your active study tracks
            </p>
          </div>

          {error && (
            <div style={{
              background: 'rgba(244, 63, 94, 0.12)',
              border: '1px solid rgba(244, 63, 94, 0.35)',
              color: 'var(--accent-rose)',
              borderRadius: '10px',
              padding: '0.8rem 1rem',
              fontSize: '0.85rem',
              marginBottom: '1.25rem'
            }}>
              ⚠️ {error}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Email</label>
              <input
                type="email"
                required
                placeholder="you@example.com"
                value={form.email}
                onChange={e => setForm(f => ({ ...f, email: e.target.value }))}
              />
            </div>

            <div className="form-group">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <label>Password</label>
                <button
                  type="button"
                  onClick={() => setShowPassword(s => !s)}
                  style={{ background: 'none', border: 'none', color: 'var(--text-accent)', fontSize: '0.75rem', cursor: 'pointer', fontWeight: 600 }}
                >
                  {showPassword ? 'Hide' : 'Show'}
                </button>
              </div>
              <input
                type={showPassword ? 'text' : 'password'}
                required
                placeholder="••••••••"
                value={form.password}
                onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
              />
            </div>

            <button
              type="submit"
              className="btn-primary"
              style={{ width: '100%', marginTop: '0.5rem', padding: '0.8rem' }}
              disabled={loading}
            >
              {loading ? 'Signing in...' : 'Sign In →'}
            </button>
          </form>

          <p style={{ textAlign: 'center', fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '1.5rem' }}>
            New here?{' '}
            <Link to="/register" style={{ fontWeight: 600, color: 'var(--text-accent)' }}>
              Create an Account
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
