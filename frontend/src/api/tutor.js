import client from './client'

export const sendMessage = (question, topicId, mode = 'explain', uploadedFilename = null) =>
  client.post('/tutor/chat', {
    message: question,
    question: question,
    topic_id: topicId || null,
    mode: mode || 'explain',
    uploaded_filename: uploadedFilename || null,
  })

export const uploadPdf = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return client.post('/tutor/upload-pdf', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
}

export const getUploadedDocuments = () =>
  client.get('/tutor/uploaded-documents')

export const deleteUploadedDocument = (filename) =>
  client.delete(`/tutor/uploaded-documents/${encodeURIComponent(filename)}`)

export const getDocumentSummary = (filename) =>
  client.post('/tutor/uploaded-documents/summary', { filename })

export const getKnowledgeBaseStats = () =>
  client.get('/tutor/knowledge-base/stats')
