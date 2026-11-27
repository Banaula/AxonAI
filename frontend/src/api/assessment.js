import client from './client'
export const startDiagnostic = (subjectId) => client.get(`/assessment/diagnostic/start?subject_id=${subjectId}`)
export const submitDiagnostic = (data) => client.post('/assessment/diagnostic/submit', data)
export const startPostModule = (topicId) => client.get(`/assessment/post-module/start?topic_id=${topicId}`)
export const submitPostModule = (data) => client.post('/assessment/post-module/submit', data)
