import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  getUploadedDocuments,
  uploadPdf,
  deleteUploadedDocument,
  getDocumentSummary
} from '../api/tutor'
import LoadingSpinner from '../components/LoadingSpinner'

export default function DocumentsPage() {
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [uploadProgressMsg, setUploadProgressMsg] = useState('')
  const [errorMsg, setErrorMsg] = useState(null)
  const [successMsg, setSuccessMsg] = useState(null)
  const [dragActive, setDragActive] = useState(false)

  // AI Study Guide Modal State
  const [selectedDoc, setSelectedDoc] = useState(null)
  const [studyGuide, setStudyGuide] = useState(null)
  const [loadingSummary, setLoadingSummary] = useState(false)

  const fileInputRef = useRef(null)
  const navigate = useNavigate()

  const loadDocuments = async () => {
    try {
      const res = await getUploadedDocuments()
      setDocuments(res.data || [])
    } catch (err) {
      console.error('Error fetching uploaded documents:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDocuments()
  }, [])

  const handleFileProcess = async (file) => {
    if (!file) return
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setErrorMsg('Only PDF documents (.pdf) are supported.')
      return
    }

    setUploading(true)
    setErrorMsg(null)
    setSuccessMsg(null)
    setUploadProgressMsg('Reading PDF pages and extracting text...')

    try {
      setTimeout(() => {
        setUploadProgressMsg('Generating 1536-dim vector embeddings via Gemini & indexing into Pinecone...')
      }, 1500)

      const res = await uploadPdf(file)
      const data = res.data || {}

      setSuccessMsg(
        `Successfully indexed "${data.filename}" (${data.chunks_count} semantic chunks across ${data.pages_count} pages) into Pinecone!`
      )
      await loadDocuments()
    } catch (err) {
      console.error('Upload error:', err)
      const detail = err.response?.data?.detail || 'Failed to upload and index document.'
      setErrorMsg(typeof detail === 'string' ? detail : JSON.stringify(detail))
    } finally {
      setUploading(false)
      setUploadProgressMsg('')
      if (fileInputRef.current) fileInputRef.current.value = ''
    }
  }

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileProcess(e.dataTransfer.files[0])
    }
  }

  const handleDelete = async (filename) => {
    if (!window.confirm(`Are you sure you want to unindex and delete "${filename}"?`)) {
      return
    }

    try {
      await deleteUploadedDocument(filename)
      setDocuments(prev => prev.filter(d => d.filename !== filename))
      setSuccessMsg(`Document "${filename}" removed from knowledge base.`)
    } catch (err) {
      console.error('Delete error:', err)
      setErrorMsg('Failed to delete document.')
    }
  }

  const handleTeachMe = (filename) => {
    navigate(`/tutor?document=${encodeURIComponent(filename)}`)
  }

  const handleGenerateStudyGuide = async (doc) => {
    setSelectedDoc(doc)
    setStudyGuide(null)
    setLoadingSummary(true)

    try {
      const res = await getDocumentSummary(doc.filename)
      setStudyGuide(res.data)
    } catch (err) {
      console.error('Summary error:', err)
      setStudyGuide({
        filename: doc.filename,
        summary: `Document indexed with ${doc.chunks_count} semantic chunks. Ready for deep Socratic questions in AI Neural Coach.`,
        key_concepts: ['Lecture Concepts', 'Algorithms & Architecture', 'Exam Questions'],
        suggested_questions: [
          'Explain the main concept from these lecture slides',
          'What are the core mechanisms and formulas covered?',
          'Give me a practice technical problem based on this document'
        ]
      })
    } finally {
      setLoadingSummary(false)
    }
  }

  const handleAskQuestion = (question) => {
    if (!selectedDoc) return
    navigate(`/tutor?document=${encodeURIComponent(selectedDoc.filename)}&prompt=${encodeURIComponent(question)}`)
  }

  return (
    <div className="dashboard-wrapper" style={{ paddingBottom: '3rem' }}>
      {/* 1. Compact Header */}
      <section className="dashboard-header-section" style={{ alignItems: 'center' }}>
        <div className="dashboard-header-content">
          <h1 className="dashboard-title">PDF Notes Library</h1>
          <p className="dashboard-subtitle">
            Upload lecture slides or textbooks to generate instant study guides and ask questions cited from your own notes.
          </p>
        </div>

        <div className="dashboard-header-actions">
          <button className="btn-primary-spacious" onClick={() => navigate('/tutor')}>
            ⚡ Open AI Coach
          </button>
        </div>
      </section>

      {/* Success / Error Alerts */}
      {successMsg && (
        <div style={{
          background: 'rgba(16, 185, 129, 0.12)',
          border: '1px solid rgba(16, 185, 129, 0.35)',
          borderRadius: '12px',
          padding: '0.85rem 1.25rem',
          color: '#34d399',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '1.25rem'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <span style={{ fontSize: '1.1rem' }}>✓</span>
            <span>{successMsg}</span>
          </div>
          <button
            onClick={() => setSuccessMsg(null)}
            style={{ background: 'none', border: 'none', color: '#34d399', cursor: 'pointer', fontSize: '1rem' }}
          >
            ✕
          </button>
        </div>
      )}

      {errorMsg && (
        <div style={{
          background: 'rgba(239, 68, 68, 0.12)',
          border: '1px solid rgba(239, 68, 68, 0.35)',
          borderRadius: '12px',
          padding: '0.85rem 1.25rem',
          color: '#f87171',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '1.25rem'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <span style={{ fontSize: '1.1rem' }}>⚠️</span>
            <span>{errorMsg}</span>
          </div>
          <button
            onClick={() => setErrorMsg(null)}
            style={{ background: 'none', border: 'none', color: '#f87171', cursor: 'pointer', fontSize: '1rem' }}
          >
            ✕
          </button>
        </div>
      )}

      {/* 2. Drag & Drop Upload Zone */}
      <section style={{ marginBottom: '2rem' }}>
        <input
          type="file"
          ref={fileInputRef}
          accept=".pdf"
          onChange={(e) => handleFileProcess(e.target.files?.[0])}
          style={{ display: 'none' }}
        />

        <div
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          onClick={() => !uploading && fileInputRef.current?.click()}
          style={{
            background: dragActive ? 'rgba(59, 130, 246, 0.12)' : 'var(--bg-surface)',
            border: dragActive ? '2px dashed #3b82f6' : '2px dashed var(--border-card)',
            borderRadius: '16px',
            padding: '2.5rem 1.5rem',
            textAlign: 'center',
            cursor: uploading ? 'wait' : 'pointer',
            transition: 'all 0.2s ease',
            boxShadow: dragActive ? '0 0 24px rgba(59, 130, 246, 0.2)' : 'none'
          }}
        >
          {uploading ? (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.75rem' }}>
              <div style={{ fontSize: '2.5rem', animation: 'spin 1.5s linear infinite' }}>⚙️</div>
              <h3 style={{ fontSize: '1.15rem', color: '#93c5fd', fontWeight: 600 }}>Indexing Your Document into Pinecone</h3>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>{uploadProgressMsg}</p>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.65rem' }}>
              <div style={{
                width: '56px',
                height: '56px',
                borderRadius: '16px',
                background: 'rgba(59, 130, 246, 0.12)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '1.75rem',
                color: '#60a5fa',
                marginBottom: '0.25rem'
              }}>
                ☁️
              </div>
              <h3 style={{ fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-main)' }}>
                Drag and drop your lecture PDF, or <span style={{ color: '#38bdf8', textDecoration: 'underline' }}>browse</span>
              </h3>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', maxWidth: '520px' }}>
                Upload PPT slides exported to PDF, handwritten notes, textbook chapters, or question banks. Up to 20MB per document.
              </p>
              <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.35rem', flexWrap: 'wrap', justifyContent: 'center' }}>
                <span style={{ fontSize: '0.72rem', background: 'var(--bg-pill)', padding: '0.2rem 0.6rem', borderRadius: '6px', color: 'var(--text-muted)' }}>
                  ✓ Instant Study Guides
                </span>
                <span style={{ fontSize: '0.72rem', background: 'var(--bg-pill)', padding: '0.2rem 0.6rem', borderRadius: '6px', color: 'var(--text-muted)' }}>
                  ✓ Page-Level Citations
                </span>
              </div>
            </div>
          )}
        </div>
      </section>

      {/* 3. "My Uploaded Documents" Library */}
      <section>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
          <div>
            <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span>📚 Your Knowledge Base</span>
              <span style={{ fontSize: '0.8rem', background: 'rgba(99, 102, 241, 0.15)', color: '#a5b4fc', padding: '0.15rem 0.6rem', borderRadius: '999px', fontWeight: 600 }}>
                {documents.length} {documents.length === 1 ? 'Document' : 'Documents'}
              </span>
            </h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
              Documents available for active interactive coaching and exam preparation.
            </p>
          </div>

          <button
            onClick={() => fileInputRef.current?.click()}
            className="btn-secondary"
            style={{ fontSize: '0.825rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}
          >
            <span>+ Upload Another PDF</span>
          </button>
        </div>

        {loading ? (
          <LoadingSpinner label="Loading your personal knowledge base..." />
        ) : documents.length === 0 ? (
          <div style={{
            background: 'var(--bg-surface)',
            border: '1px solid var(--border-card)',
            borderRadius: '16px',
            padding: '3rem 1.5rem',
            textAlign: 'center'
          }}>
            <div style={{ fontSize: '3rem', marginBottom: '0.75rem' }}>📭</div>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '0.35rem' }}>
              No custom documents uploaded yet
            </h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', maxWidth: '480px', margin: '0 auto 1.25rem auto' }}>
              Upload your course slides or notes above. Once indexed into Pinecone, Axon AI will teach you directly from them with exact page citations!
            </p>
            <button
              onClick={() => fileInputRef.current?.click()}
              className="btn-primary"
              style={{ fontSize: '0.875rem' }}
            >
              Upload Your First Notes PDF
            </button>
          </div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(360px, 1fr))', gap: '1.25rem' }}>
            {documents.map((doc, idx) => (
              <div
                key={idx}
                style={{
                  background: 'var(--bg-surface)',
                  border: '1px solid var(--border-card)',
                  borderRadius: '14px',
                  padding: '1.25rem',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '1rem',
                  position: 'relative',
                  transition: 'all 0.2s ease',
                  boxShadow: '0 4px 20px rgba(0, 0, 0, 0.25)'
                }}
              >
                {/* Top Row: Icon + Filename + Delete */}
                <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: '0.75rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', overflow: 'hidden' }}>
                    <div style={{
                      width: '40px',
                      height: '40px',
                      borderRadius: '10px',
                      background: 'linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(244, 63, 94, 0.15) 100%)',
                      border: '1px solid rgba(239, 68, 68, 0.25)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontSize: '1.25rem',
                      flexShrink: 0
                    }}>
                      📄
                    </div>
                    <div style={{ overflow: 'hidden' }}>
                      <h4 style={{
                        fontSize: '0.95rem',
                        fontWeight: 600,
                        color: 'var(--text-main)',
                        whiteSpace: 'nowrap',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis'
                      }} title={doc.filename}>
                        {doc.filename}
                      </h4>
                      <div style={{ fontSize: '0.72rem', color: 'var(--text-subtle)' }}>
                        {doc.uploaded_at ? `Uploaded ${doc.uploaded_at}` : 'Ready for tutoring'}
                      </div>
                    </div>
                  </div>

                  <button
                    onClick={() => handleDelete(doc.filename)}
                    title="Unindex & Delete Document"
                    style={{
                      background: 'transparent',
                      border: 'none',
                      color: 'var(--text-subtle)',
                      cursor: 'pointer',
                      fontSize: '0.95rem',
                      padding: '0.25rem',
                      borderRadius: '6px',
                      transition: 'color 0.15s ease'
                    }}
                    onMouseEnter={(e) => e.target.style.color = '#f87171'}
                    onMouseLeave={(e) => e.target.style.color = 'var(--text-subtle)'}
                  >
                    🗑️
                  </button>
                </div>

                {/* Metadata Pills */}
                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                  <span style={{
                    fontSize: '0.72rem',
                    color: '#34d399',
                    background: 'rgba(16, 185, 129, 0.12)',
                    border: '1px solid rgba(16, 185, 129, 0.25)',
                    padding: '0.15rem 0.5rem',
                    borderRadius: '6px',
                    fontWeight: 600,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.3rem'
                  }}>
                    <span style={{ width: '5px', height: '5px', borderRadius: '50%', background: '#10b981' }} />
                    Ready
                  </span>
                  <span style={{
                    fontSize: '0.72rem',
                    color: 'var(--text-cyan)',
                    background: 'rgba(59, 130, 246, 0.1)',
                    border: '1px solid rgba(59, 130, 246, 0.2)',
                    padding: '0.15rem 0.5rem',
                    borderRadius: '6px'
                  }}>
                    {doc.chunks_count} sections
                  </span>
                  <span style={{
                    fontSize: '0.72rem',
                    color: 'var(--text-muted)',
                    background: 'var(--bg-pill)',
                    padding: '0.15rem 0.5rem',
                    borderRadius: '6px'
                  }}>
                    {doc.pages_count} {doc.pages_count === 1 ? 'page' : 'pages'}
                  </span>
                  {doc.size_kb > 0 && (
                    <span style={{
                      fontSize: '0.72rem',
                      color: 'var(--text-subtle)',
                      background: 'rgba(255, 255, 255, 0.03)',
                      padding: '0.15rem 0.5rem',
                      borderRadius: '6px'
                    }}>
                      {doc.size_kb} KB
                    </span>
                  )}
                </div>

                {/* Action Buttons */}
                <div style={{ display: 'flex', gap: '0.65rem', marginTop: 'auto', paddingTop: '0.5rem' }}>
                  <button
                    onClick={() => handleTeachMe(doc.filename)}
                    style={{
                      flex: 1,
                      background: 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)',
                      color: '#ffffff',
                      border: 'none',
                      borderRadius: '8px',
                      padding: '0.55rem 0.85rem',
                      fontSize: '0.825rem',
                      fontWeight: 600,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      gap: '0.45rem',
                      boxShadow: '0 2px 8px rgba(37, 99, 235, 0.3)',
                      transition: 'all 0.15s ease'
                    }}
                    onMouseEnter={(e) => e.target.style.opacity = '0.9'}
                    onMouseLeave={(e) => e.target.style.opacity = '1'}
                  >
                    <span>⚡ Teach Me This PDF</span>
                  </button>

                  <button
                    onClick={() => handleGenerateStudyGuide(doc)}
                    style={{
                      background: 'rgba(255, 255, 255, 0.05)',
                      color: '#93c5fd',
                      border: '1px solid rgba(59, 130, 246, 0.25)',
                      borderRadius: '8px',
                      padding: '0.55rem 0.75rem',
                      fontSize: '0.825rem',
                      fontWeight: 500,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.35rem',
                      transition: 'all 0.15s ease'
                    }}
                    title="Generate executive study guide and key concepts"
                    onMouseEnter={(e) => e.target.style.background = 'rgba(59, 130, 246, 0.12)'}
                    onMouseLeave={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.05)'}
                  >
                    <span>💡 Study Guide</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* 4. AI Study Guide Modal */}
      {selectedDoc && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0, 0, 0, 0.75)',
          backdropFilter: 'blur(6px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100,
          padding: '1.5rem'
        }}>
          <div style={{
            background: 'var(--bg-modal)',
            border: '1px solid var(--border-card)',
            borderRadius: '18px',
            width: '100%',
            maxWidth: '640px',
            maxHeight: '85vh',
            overflowY: 'auto',
            padding: '1.75rem',
            boxShadow: 'var(--shadow-hover)',
            position: 'relative'
          }}>
            {/* Modal Header */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1.25rem' }}>
              <div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-cyan)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                  AI Study Guide
                </div>
                <h3 style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-main)', marginTop: '0.2rem' }}>
                  {selectedDoc.filename}
                </h3>
              </div>
              <button
                onClick={() => setSelectedDoc(null)}
                style={{
                  background: 'var(--bg-pill)',
                  border: 'none',
                  color: 'var(--text-muted)',
                  borderRadius: '50%',
                  width: '32px',
                  height: '32px',
                  cursor: 'pointer',
                  fontSize: '0.9rem'
                }}
              >
                ✕
              </button>
            </div>

            {loadingSummary ? (
              <div style={{ padding: '2.5rem 0', textAlign: 'center' }}>
                <LoadingSpinner label="Generating study guide..." />
              </div>
            ) : studyGuide ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                {/* Executive Summary */}
                <div style={{
                  background: 'var(--bg-surface-elevated)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: '12px',
                  padding: '1rem'
                }}>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-accent)', fontWeight: 600, marginBottom: '0.35rem' }}>
                    📌 Overview
                  </div>
                  <p style={{ fontSize: '0.875rem', color: 'var(--text-main)', lineHeight: '1.6' }}>
                    {studyGuide.summary}
                  </p>
                </div>

                {/* Key Concepts Tags */}
                <div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600, marginBottom: '0.5rem' }}>
                    🎯 Key Topics
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                    {studyGuide.key_concepts?.map((c, i) => (
                      <span
                        key={i}
                        style={{
                          fontSize: '0.75rem',
                          background: 'rgba(99, 102, 241, 0.12)',
                          border: '1px solid rgba(99, 102, 241, 0.25)',
                          color: 'var(--text-accent)',
                          padding: '0.25rem 0.65rem',
                          borderRadius: '999px'
                        }}
                      >
                        {c}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Suggested Socratic Questions */}
                <div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600, marginBottom: '0.5rem' }}>
                    💡 Questions to Explore
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                    {studyGuide.suggested_questions?.map((q, i) => (
                      <button
                        key={i}
                        onClick={() => handleAskQuestion(q)}
                        style={{
                          background: 'var(--bg-surface-elevated)',
                          border: '1px solid var(--border-subtle)',
                          borderRadius: '10px',
                          padding: '0.65rem 0.85rem',
                          textAlign: 'left',
                          color: 'var(--text-main)',
                          fontSize: '0.825rem',
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          gap: '0.5rem'
                        }}
                      >
                        <span>❓ &ldquo;{q}&rdquo;</span>
                        <span style={{ color: 'var(--text-cyan)', fontSize: '0.8rem' }}>Ask →</span>
                      </button>
                    ))}
                  </div>
                </div>

                {/* Full Study CTA */}
                <div style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '1rem', display: 'flex', justifyContent: 'flex-end', gap: '0.75rem' }}>
                  <button
                    onClick={() => setSelectedDoc(null)}
                    className="btn-secondary btn-sm"
                  >
                    Close
                  </button>
                  <button
                    onClick={() => handleTeachMe(selectedDoc.filename)}
                    className="btn-primary btn-sm"
                  >
                    ⚡ Teach Me This PDF
                  </button>
                </div>
              </div>
            ) : null}
          </div>
        </div>
      )}
    </div>
  )
}
