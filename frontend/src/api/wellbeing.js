import client from './client'
export const getWellbeingStatus = () => client.get('/wellbeing/status')
export const getQuestionHint = (questionId) => client.get(`/wellbeing/question/${questionId}/hint`)
