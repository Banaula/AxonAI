import client from './client'

export const getSchedule = (subjectId = null) =>
  client.get(`/schedule/my-schedule${subjectId ? `?subject_id=${subjectId}` : ''}`)

export const completeItem = (id) => client.post(`/schedule/${id}/complete`)

export const enrollSubject = (subjectId) => client.post(`/schedule/enroll?subject_id=${subjectId}`)

