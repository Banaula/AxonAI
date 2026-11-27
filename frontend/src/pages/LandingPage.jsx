import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useLayout } from '../context/LayoutContext'

export default function LandingPage() {
  const { isAuth } = useAuth()
  const { theme, toggleTheme } = useLayout()
  const navigate = useNavigate()

  const features = [
    {
      icon: '🎯',
      title: 'Baseline Knowledge Check',
      desc: 'Start any topic with a quick MCQ assessment to identify gaps before building your plan.'
    },
    {
      icon: '🗺️',
      title: 'Adaptive Study Schedule',
      desc: 'Prerequisite-ordered milestones tailored to your diagnostic results and updated as you progress.'
    },
    {
      icon: '🤖',
      title: 'Socratic AI Coach',
      desc: 'Step-by-step explanations grounded in verified textbooks, online sources, or your own PDFs.'
    },
    {
      icon: '📄',
      title: 'PDF Notes Library',
      desc: 'Upload lecture slides or notes to generate instant study guides and cited explanations.'
    }
  ]

  const subjects = [
    { code: 'CS-301', name: 'Operating Systems', icon: '💻' },
    { code: 'CS-302', name: 'Database Management Systems', icon: '🗄️' },
    { code: 'CS-303', name: 'Computer Networks', icon: '🌐' },
    { code: 'CS-304', name: 'Data Structures & Algorithms', icon: '⚡' },
    { code: 'CS-305', name: 'System Design', icon: '🏗️' },
    { code: 'ANY', name: 'Custom Topics & PDFs', icon: '🌐' },
  ]

  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg-canvas)', color: 'var(--text-main)', display: 'flex', flexDirection: 'column' }}>
      {/* Clean Navbar */}
      <header style={{
        height: '56px',
        borderBottom: '1px solid var(--border-subtle)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '0 1.5rem',
        background: 'var(--bg-topbar)',
        backdropFilter: 'blur(16px)',
        position: 'sticky',
        top: 0,
        zIndex: 100
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', cursor: 'pointer' }} onClick={() => navigate('/')}>
          <div className="brand-icon">⚡</div>
          <span className="brand-title">
            AxonAI <span className="brand-edition-tag">PRO</span>
          </span>
        </div>

        <nav style={{ display: 'flex', alignItems: 'center', gap: '0.9rem' }}>
          <button
            onClick={toggleTheme}
            style={{
              background: 'var(--bg-surface)',
              border: '1px solid var(--border-card)',
              color: 'var(--text-main)',
              borderRadius: '999px',
              padding: '0.32rem 0.7rem',
              cursor: 'pointer',
              fontSize: '0.78rem',
              fontWeight: 600
            }}
          >
            {theme === 'dark' ? '☀️ Light' : '🌙 Dark'}
          </button>

          <button
            onClick={() => navigate(isAuth ? '/dashboard' : '/login')}
            className="btn-ghost btn-sm"
            style={{ color: 'var(--text-main)', fontWeight: 600 }}
          >
            {isAuth ? 'Dashboard →' : 'Sign In'}
          </button>

          {!isAuth && (
            <button
              onClick={() => navigate('/register')}
              className="btn-primary btn-sm"
            >
              Get Started
            </button>
          )}
        </nav>
      </header>

      {/* Hero Section */}
      <section style={{
        padding: '3.5rem 1.5rem 2.5rem 1.5rem',
        maxWidth: '960px',
        margin: '0 auto',
        textAlign: 'center',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center'
      }}>
        <span className="hero-welcome-badge">Adaptive Learning Platform</span>

        <h1 style={{
          fontSize: '2.5rem',
          fontWeight: 800,
          lineHeight: '1.18',
          letterSpacing: '-0.03em',
          color: 'var(--text-main)',
          maxWidth: '760px',
          marginBottom: '1rem'
        }}>
          Learn Any Subject with Personalized Study Plans & AI Coaching
        </h1>

        <p style={{
          fontSize: '1rem',
          color: 'var(--text-muted)',
          maxWidth: '600px',
          lineHeight: '1.6',
          marginBottom: '2rem'
        }}>
          Assess your baseline knowledge, follow a structured prerequisite plan, upload your own PDF notes, and verify mastery as you progress.
        </p>

        <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap', justifyContent: 'center', marginBottom: '2.5rem' }}>
          {isAuth ? (
            <button onClick={() => navigate('/dashboard')} className="btn-hero-primary">
              Go to Dashboard →
            </button>
          ) : (
            <>
              <button onClick={() => navigate('/login')} className="btn-hero-primary">
                Sign In →
              </button>
              <button onClick={() => navigate('/register')} className="btn-hero-secondary">
                Create Free Account
              </button>
            </>
          )}
        </div>

        {/* Concise Loop Strip */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.6rem',
          padding: '0.75rem 1.15rem',
          background: 'var(--bg-surface)',
          border: '1px solid var(--border-card)',
          borderRadius: '14px',
          overflowX: 'auto',
          maxWidth: '100%'
        }}>
          {['1. Benchmark Quiz', '2. Adaptive Plan', '3. AI Tutor & Notes', '4. Mastery Check'].map((step, idx) => (
            <div key={idx} style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <span style={{
                fontSize: '0.8rem',
                fontWeight: 600,
                color: idx === 0 ? '#ffffff' : 'var(--text-main)',
                background: idx === 0 ? 'var(--primary)' : 'var(--bg-surface-elevated)',
                padding: '0.3rem 0.7rem',
                borderRadius: '8px',
                whiteSpace: 'nowrap'
              }}>
                {step}
              </span>
              {idx < 3 && <span style={{ color: 'var(--text-subtle)' }}>→</span>}
            </div>
          ))}
        </div>
      </section>

      {/* Core Capabilities */}
      <section style={{ padding: '2rem 1.5rem', maxWidth: '1040px', margin: '0 auto', width: '100%' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem' }}>
          {features.map((feat, idx) => (
            <div key={idx} className="bento-card" style={{ padding: '1.25rem', borderRadius: '14px' }}>
              <div style={{ fontSize: '1.6rem', marginBottom: '0.65rem' }}>{feat.icon}</div>
              <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-main)', marginBottom: '0.35rem' }}>
                {feat.title}
              </h3>
              <p style={{ fontSize: '0.825rem', color: 'var(--text-muted)', lineHeight: '1.5', margin: 0 }}>
                {feat.desc}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* Available Tracks */}
      <section style={{ padding: '1.5rem 1.5rem 3rem 1.5rem', maxWidth: '1040px', margin: '0 auto', width: '100%' }}>
        <div style={{ textAlign: 'center', marginBottom: '1.25rem' }}>
          <h2 style={{ fontSize: '1.45rem', fontWeight: 800, color: 'var(--text-main)', marginBottom: '0.25rem' }}>
            Verified Subjects & Custom Topics
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
            Start with core indexed courses, search any topic worldwide, or upload your own PDFs.
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '0.85rem' }}>
          {subjects.map((s, idx) => (
            <div
              key={idx}
              className="bento-card"
              onClick={() => navigate(isAuth ? '/subjects' : '/login')}
              style={{ padding: '1rem', cursor: 'pointer', borderRadius: '12px' }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
                <span style={{ fontSize: '1.3rem' }}>{s.icon}</span>
                <span className="course-code-badge">{s.code}</span>
              </div>
              <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                {s.name}
              </h4>
            </div>
          ))}
        </div>
      </section>

      <footer style={{
        marginTop: 'auto',
        borderTop: '1px solid var(--border-subtle)',
        padding: '1.75rem',
        background: 'var(--bg-surface)',
        textAlign: 'center',
        fontSize: '0.8rem',
        color: 'var(--text-subtle)'
      }}>
        AxonAI – Adaptive Learning & Study Platform
      </footer>
    </div>
  )
}
