import React from 'react'

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error }
  }

  componentDidCatch(error, errorInfo) {
    console.error("ErrorBoundary caught an error:", error, errorInfo)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{
          minHeight: '80vh',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '2rem',
          textAlign: 'center',
          color: '#f8fafc',
          background: '#090d16'
        }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>⚡</div>
          <h2 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: '0.5rem' }}>
            Telemetry Render Interrupted
          </h2>
          <p style={{ color: '#94a3b8', maxWidth: '480px', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
            {this.state.error?.message || "An unexpected state error occurred while rendering this view."}
          </p>
          <div style={{ display: 'flex', gap: '1rem' }}>
            <button
              onClick={() => { this.setState({ hasError: false }); window.location.href = '/dashboard' }}
              style={{
                background: '#6366f1',
                color: '#fff',
                border: 'none',
                borderRadius: '8px',
                padding: '0.65rem 1.25rem',
                cursor: 'pointer',
                fontWeight: 600
              }}
            >
              Return to Dashboard →
            </button>
            <button
              onClick={() => window.location.reload()}
              style={{
                background: '#1e293b',
                color: '#cbd5e1',
                border: '1px solid #334155',
                borderRadius: '8px',
                padding: '0.65rem 1.25rem',
                cursor: 'pointer'
              }}
            >
              Reload View ↻
            </button>
          </div>
        </div>
      )
    }
    return this.props.children
  }
}
