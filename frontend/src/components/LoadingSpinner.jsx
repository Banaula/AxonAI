export default function LoadingSpinner({ label = 'Loading...' }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '2rem', gap: '1rem' }}>
      <div className="spinner" />
      <p style={{ color: '#6b7280' }}>{label}</p>
    </div>
  )
}
