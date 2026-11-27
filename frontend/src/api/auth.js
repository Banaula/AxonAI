import client from './client'

export const register = (data) => client.post('/auth/register', data)

export const login = async (email, password) => {
  const form = new URLSearchParams()
  form.append('username', (email || '').trim().toLowerCase())
  form.append('password', password || '')
  const res = await client.post('/auth/login', form, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  })
  return res.data
}

export const getMe = () => client.get('/auth/me')

export const updateProfile = (data) => client.put('/auth/profile', data)
