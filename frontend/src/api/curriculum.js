import client from './client'
export const getSubjects = () => client.get('/curriculum/subjects')
export const getTopics = (subjectId) => client.get(`/curriculum/subjects/${subjectId}/topics`)
export const uploadSyllabus = (syllabusData) => client.post('/curriculum/syllabus/load', syllabusData)
export const resolveTopic = (query) => client.post('/curriculum/resolve-topic', { query })
