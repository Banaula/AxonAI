export default function MasteryBadge({ score, status }) {
  const colors = {
    mastered: { bg: 'rgba(16, 185, 129, 0.14)', text: 'var(--text-emerald)', border: 'rgba(16, 185, 129, 0.35)' },
    learning: { bg: 'rgba(99, 102, 241, 0.14)', text: 'var(--text-accent)', border: 'rgba(99, 102, 241, 0.35)' },
    struggling: { bg: 'rgba(244, 63, 94, 0.14)', text: 'var(--accent-rose)', border: 'rgba(244, 63, 94, 0.35)' },
    not_started: { bg: 'var(--bg-pill)', text: 'var(--text-muted)', border: 'var(--border-subtle)' },
  }
  const c = colors[status] || colors.not_started
  return (
    <span style={{
      background: c.bg,
      color: c.text,
      border: `1px solid ${c.border}`,
      borderRadius: '999px',
      padding: '0.2rem 0.75rem',
      fontSize: '0.75rem',
      fontWeight: 700,
      letterSpacing: '0.02em',
      display: 'inline-flex',
      alignItems: 'center',
      gap: '0.35rem',
    }}>
      <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: c.text }} />
      {status === 'not_started' ? 'Not Started' : `${score}%`}
    </span>
  )
}
