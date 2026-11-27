import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useLayout } from '../context/LayoutContext'

export default function RegisterPage() {
  const { register, login, isAuth, loadingAuth } = useAuth()
  const { theme, toggleTheme } = useLayout()
  const navigate = useNavigate()
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [statusText, setStatusText] = useState('')

  useEffect(() => {
    if (isAuth && !loadingAuth) {
      navigate('/dashboard', { replace: true })
    }
  }, [isAuth, loadingAuth, navigate])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    setStatusText('Creating profile...')

    try {
      await register({
        name: form.name.trim(),
        full_name: form.name.trim(),
        email: form.email.trim(),
        password: form.password,
      })

      setStatusText('Signing in...')
      try {
        await login(form.email.trim(), form.password)
        navigate('/dashboard')
      } catch {
        navigate('/login')
      }
    } catch (err) {
      const detail = err.response?.data?.detail
      if (err.code === 'ECONNABORTED' || err.message?.includes('timeout')) {
        setError('Server took too long to respond. Please retry.')
      } else if (Array.isArray(detail)) {
        setError(detail.map(d => d.msg || JSON.stringify(d)).join(', '))
      } else if (typeof detail === 'object' && detail !== null) {
        setError(JSON.stringify(detail))
      } else {
        setError(detail || 'Registration failed. Please check your details.')
      }
    } finally {
      setLoading(false)
      setStatusText('')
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
          <span className="hero-welcome-badge">⚡ Join AxonAI</span>

          <h1 className="auth-hero-title">
            Personalized Study. <br />
            <span className="auth-hero-gradient-text">Zero Knowledge Gaps.</span>
          </h1>

          <p style={{ color: 'var(--text-muted)', fontSize: '1rem', lineHeight: '1.6', maxWidth: '480px', marginBottom: '2rem' }}>
            Learn any subject at your own pace with adaptive schedules, instant PDF notes analysis, and guided quizzes.
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', maxWidth: '460px' }}>
            {[
              { icon: '📚', title: 'Any Topic or PDF', desc: 'Study verified subjects, search online topics, or upload lecture PDFs.' },
              { icon: '📝', title: 'Continuous Adaptation', desc: 'Your plan evolves automatically based on quiz mastery and progress.' }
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
          <div style={{ marginBottom: '1.5rem' }}>
            <h2 style={{ fontSize: '1.65rem', fontWeight: 800, color: 'var(--text-main)', marginBottom: '0.35rem' }}>
              Create Account
            </h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
              Set up your personal learning workspace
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
              <label>Full Name</label>
              <input
                required
                placeholder="Enter your name"
                value={form.name}
                onChange={e => setForm(f => ({ ...f, name: e.target.value }))}
              />
            </div>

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
              <label>Password (Min 6 Characters)</label>
              <input
                type="password"
                required
                minLength={6}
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
              {loading ? (statusText || 'Creating account...') : 'Create Account →'}
            </button>
          </form>

          <p style={{ textAlign: 'center', fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '1.5rem' }}>
            Already have an account?{' '}
            <Link to="/login" style={{ fontWeight: 600, color: 'var(--text-accent)' }}>
              Sign In
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
