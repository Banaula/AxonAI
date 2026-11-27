import axios from 'axios'

const client = axios.create({
  baseURL: '/api/v1',
  timeout: 90000,
})

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('axonai_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      // Clear invalid credentials from browser
      localStorage.removeItem('axonai_token')
      localStorage.removeItem('axonai_user')
      // If student is on a protected route, route them to login
      const publicPaths = ['/login', '/register', '/']
      if (!publicPaths.includes(window.location.pathname)) {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export default client
