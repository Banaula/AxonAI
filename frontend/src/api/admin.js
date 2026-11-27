import client from './client'

export const getIngestionStatus = () => client.get('/admin/ingestion-status')
export const getQuestionsQueue = (subjectId) => client.get(`/admin/questions/queue${subjectId ? `?subject_id=${subjectId}` : ''}`)
export const verifyQuestion = (questionId, data) => client.post(`/admin/questions/${questionId}/verify`, data)
export const getRetrievalLogs = () => client.get('/admin/retrieval-logs')
