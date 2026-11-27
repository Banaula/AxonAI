import client from './client'
export const resume = () => client.get('/student/resume')
export const getMastery = () => client.get('/student/mastery')
export const getProgressReport = (subjectId = 1) =>
  client.get(`/student/progress-report?subject_id=${subjectId}`)
