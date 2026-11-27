import { useEffect, useState } from 'react'
import { getWellbeingStatus } from '../api/wellbeing'

const SEVERITY_CONFIG = {
  HIGH: {
    bg: 'rgba(239, 68, 68, 0.12)',
    border: 'rgba(239, 68, 68, 0.35)',
    text: 'var(--accent-rose)',
    icon: '🛑',
  },
  MEDIUM: {
    bg: 'rgba(245, 158, 11, 0.12)',
    border: 'rgba(245, 158, 11, 0.35)',
    text: 'var(--accent-amber)',
    icon: '⚠️',
  },
  LOW: {
    bg: 'rgba(59, 130, 246, 0.12)',
    border: 'rgba(59, 130, 246, 0.35)',
    text: 'var(--text-cyan)',
    icon: 'ℹ️',
  },
}

export default function WellbeingBanner() {
  const [status, setStatus] = useState(null)

  useEffect(() => {
    getWellbeingStatus()
      .then(r => setStatus(r.data))
      .catch(() => {})
  }, [])

  if (!status || status.is_healthy || !status.alerts || status.alerts.length === 0) {
    return null
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', marginBottom: '1.75rem' }}>
      {status.alerts.map((alert, i) => {
        const cfg = SEVERITY_CONFIG[alert.severity] || SEVERITY_CONFIG.LOW
        return (
          <div
            key={i}
            style={{
              background: cfg.bg,
              border: `1px solid ${cfg.border}`,
              borderRadius: '12px',
              padding: '0.85rem 1.25rem',
              display: 'flex',
              alignItems: 'center',
              gap: '0.85rem',
            }}
          >
            <span style={{ fontSize: '1.25rem' }}>{cfg.icon}</span>
            <div style={{ flex: 1, fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
              <strong style={{ color: cfg.text, textTransform: 'capitalize' }}>
                {alert.rule.replace(/_/g, ' ')}:
              </strong>{' '}
              {alert.adaptation_recommendation}
            </div>
          </div>
        )
      })}
    </div>
  )
}
