import { useEffect, useState, useMemo } from 'react'
import { useNavigate } from 'react-router-dom'
import { getSubjects } from '../api/curriculum'
import LoadingSpinner from '../components/LoadingSpinner'
import TopicLaunchpadModal from '../components/TopicLaunchpadModal'

const SUBJECT_METADATA = {
  'Operating Systems': {
    code: 'CS-301',
    icon: '💻',
    category: 'Systems',
    keywords: ['kernel', 'syscall', 'process', 'scheduling', 'virtual memory', 'paging', 'deadlock', 'semaphore', 'tlb'],
    topicPills: ['Kernel Architecture', 'Paging & TLB', 'Semaphores']
  },
  'Database Management Systems': {
    code: 'CS-302',
    icon: '🗄️',
    category: 'Data & AI',
    keywords: ['sql', 'relational', 'normalization', '1nf', '2nf', '3nf', 'bcnf', 'b+ tree', 'indexing', 'acid', 'wal'],
    topicPills: ['3NF / BCNF', 'B+ Tree Indexing', 'ACID & WAL']
  },
  'Computer Networks': {
    code: 'CS-303',
    icon: '🌐',
    category: 'Networks & Security',
    keywords: ['osi', 'tcp', 'udp', 'ip', 'congestion control', 'slow start', 'routing', 'dijkstra', 'dns', 'http', 'tls'],
    topicPills: ['OSI Stack', 'TCP Handshake', 'Routing']
  },
  'Data Structures & Algorithms': {
    code: 'CS-304',
    icon: '⚡',
    category: 'Algorithms & Theory',
    keywords: ['big-o', 'asymptotic', 'master theorem', 'avl tree', 'red-black tree', 'graph', 'bfs', 'dfs', 'dp'],
    topicPills: ['Big-O Complexity', 'Trees & Graphs', 'Dynamic Programming']
  },
  'System Design & Distributed Systems': {
    code: 'CS-305',
    icon: '🏗️',
    category: 'Systems',
    keywords: ['horizontal scaling', 'load balancer', 'consistent hashing', 'cache', 'redis', 'sharding', 'cap theorem', 'kafka'],
    topicPills: ['Consistent Hashing', 'Sharding', 'CAP Theorem']
  }
}

const CANONICAL_CATALOG = [
  { name: 'Operating Systems', description: 'Kernel architecture, process concurrency, virtual memory paging, and CPU scheduling.' },
  { name: 'Database Management Systems', description: 'Relational schemas, SQL optimization, B+ tree indexing, and ACID recovery.' },
  { name: 'Computer Networks', description: 'Layered protocols, packet routing, reliable TCP flow control, and sockets.' },
  { name: 'Data Structures & Algorithms', description: 'Complexity analysis, balanced trees, graph traversal, and dynamic programming.' },
  { name: 'System Design & Distributed Systems', description: 'Horizontal scaling, load balancing, consensus, caching, and distributed storage.' }
]

export default function SubjectSelectPage() {
  const [subjects, setSubjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('All')
  const [activeTopicQuery, setActiveTopicQuery] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    setLoading(true)
    getSubjects()
      .then(r => {
        const dbSubjects = r.data || []
        const dbMap = new Map(dbSubjects.map(s => [s.name.toLowerCase().trim(), s]))

        const merged = CANONICAL_CATALOG.map((canon, index) => {
          const match = dbMap.get(canon.name.toLowerCase().trim())
          if (match) {
            dbMap.delete(canon.name.toLowerCase().trim())
            return match
          }
          return {
            id: `canon_${index + 1}`,
            name: canon.name,
            description: canon.description,
            is_virtual: true
          }
        })

        for (const extra of dbMap.values()) {
          merged.push(extra)
        }

        setSubjects(merged)
      })
      .catch(() => {
        setSubjects(CANONICAL_CATALOG.map((c, i) => ({ id: `canon_${i + 1}`, ...c, is_virtual: true })))
      })
      .finally(() => setLoading(false))
  }, [])

  const categories = ['All', 'Systems', 'Data & AI', 'Networks & Security', 'Algorithms & Theory']

  const filteredSubjects = useMemo(() => {
    return subjects.filter(s => {
      const meta = SUBJECT_METADATA[s.name] || {
        code: 'CUSTOM',
        category: 'Systems',
        keywords: [s.name.toLowerCase()]
      }

      if (categoryFilter !== 'All' && meta.category !== categoryFilter) {
        return false
      }

      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase().trim()
        const matchTitle = s.name.toLowerCase().includes(q)
        const matchCode = meta.code?.toLowerCase().includes(q)
        const matchDesc = s.description?.toLowerCase().includes(q)
        const matchKeywords = meta.keywords?.some(k => k.toLowerCase().includes(q))
        const matchPills = meta.topicPills?.some(p => p.toLowerCase().includes(q))
        if (!matchTitle && !matchCode && !matchDesc && !matchKeywords && !matchPills) {
          return false
        }
      }

      return true
    })
  }, [subjects, searchQuery, categoryFilter])

  if (loading) return <LoadingSpinner label="Loading subjects..." />

  return (
    <div className="dashboard-wrapper">
      {/* Clean Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.25rem' }}>
        <div>
          <h1 className="dashboard-title">Subjects Catalog</h1>
          <p className="dashboard-subtitle">
            Pick any verified subject below, or search any custom topic in the top bar.
          </p>
        </div>

        <button onClick={() => navigate('/documents')} className="btn-secondary-spacious">
          📄 Upload PDF Notes
        </button>
      </div>

      {/* Search & Filter Bar */}
      <div style={{
        display: 'flex',
        gap: '0.75rem',
        alignItems: 'center',
        flexWrap: 'wrap',
        background: 'var(--bg-surface)',
        border: '1px solid var(--border-card)',
        borderRadius: '12px',
        padding: '0.6rem 0.9rem',
        marginBottom: '1.25rem'
      }}>
        <div style={{
          flex: 1,
          minWidth: '220px',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          background: 'var(--bg-surface-elevated)',
          border: '1px solid var(--border-subtle)',
          borderRadius: '8px',
          padding: '0.4rem 0.75rem'
        }}>
          <span style={{ color: 'var(--text-muted)' }}>🔍</span>
          <input
            type="text"
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            placeholder="Filter subjects (e.g. OS, DBMS, Python)..."
            style={{
              flex: 1,
              background: 'transparent',
              border: 'none',
              color: 'var(--text-main)',
              fontSize: '0.85rem',
              outline: 'none'
            }}
          />
          {searchQuery && (
            <button
              onClick={() => setSearchQuery('')}
              style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}
            >
              ✕
            </button>
          )}
        </div>

        <div style={{ display: 'flex', gap: '0.35rem', flexWrap: 'wrap' }}>
          {categories.map(cat => (
            <button
              key={cat}
              onClick={() => setCategoryFilter(cat)}
              style={{
                background: categoryFilter === cat ? 'var(--primary)' : 'var(--bg-pill)',
                color: categoryFilter === cat ? '#ffffff' : 'var(--text-muted)',
                border: categoryFilter === cat ? '1px solid var(--primary)' : '1px solid var(--border-subtle)',
                borderRadius: '6px',
                padding: '0.35rem 0.65rem',
                fontSize: '0.75rem',
                fontWeight: 600,
                cursor: 'pointer'
              }}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {/* Subject Grid */}
      {filteredSubjects.length === 0 ? (
        <div className="bento-card" style={{ textAlign: 'center', padding: '2.5rem 1.5rem' }}>
          <h3 style={{ color: 'var(--text-main)', marginBottom: '0.4rem' }}>No matching subjects</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', marginBottom: '1rem' }}>
            Want to study &ldquo;{searchQuery}&rdquo;? Launch it as a custom topic right away!
          </p>
          <div style={{ display: 'flex', gap: '0.65rem', justifyContent: 'center', flexWrap: 'wrap' }}>
            {searchQuery.trim() && (
              <button className="btn-primary btn-sm" onClick={() => setActiveTopicQuery(searchQuery.trim())}>
                🚀 Launch &ldquo;{searchQuery.trim()}&rdquo;
              </button>
            )}
            <button className="btn-secondary btn-sm" onClick={() => { setSearchQuery(''); setCategoryFilter('All') }}>
              Show All Subjects
            </button>
          </div>
        </div>
      ) : (
        <div className="subject-grid">
          {filteredSubjects.map(s => {
            const meta = SUBJECT_METADATA[s.name] || {
              code: 'CUSTOM',
              icon: '📚',
              topicPills: ['Diagnostic', 'Study Plan', 'AI Coach']
            }

            return (
              <div
                key={s.id || s.name}
                className="subject-card"
                onClick={() => setActiveTopicQuery(s.name)}
                style={{ padding: '1.35rem' }}
              >
                <div>
                  <div className="subject-top-row" style={{ marginBottom: '0.85rem' }}>
                    <div className="subject-icon-box" style={{ width: '44px', height: '44px', fontSize: '1.45rem' }}>{meta.icon}</div>
                    <span className="subject-code-badge">{meta.code}</span>
                  </div>

                  <h3 className="subject-card-name" style={{ marginBottom: '0.3rem' }}>{s.name}</h3>
                  <p className="subject-card-desc" style={{ marginBottom: '0.9rem' }}>
                    {s.description || 'Structured prerequisite study plan with diagnostic benchmark.'}
                  </p>

                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem' }}>
                    {(meta.topicPills || []).slice(0, 3).map((pill, pi) => (
                      <span
                        key={pi}
                        style={{
                          fontSize: '0.7rem',
                          fontWeight: 600,
                          background: 'var(--bg-pill)',
                          border: '1px solid var(--border-subtle)',
                          borderRadius: '4px',
                          padding: '0.15rem 0.45rem',
                          color: 'var(--text-secondary)'
                        }}
                      >
                        {pill}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="subject-footer-meta" style={{ marginTop: '1rem', paddingTop: '0.75rem' }}>
                  <span className="subject-meta-pill">Adaptive Track</span>
                  <span className="subject-launch-arrow">Explore & Start →</span>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {activeTopicQuery && (
        <TopicLaunchpadModal
          query={activeTopicQuery}
          onClose={() => setActiveTopicQuery(null)}
        />
      )}
    </div>
  )
}
