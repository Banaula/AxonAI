import { createContext, useContext, useState, useEffect } from 'react'
import { login as apiLogin, register as apiRegister, getMe } from '../api/auth'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('axonai_token'))
  const [user, setUser] = useState(() => {
    try { return JSON.parse(localStorage.getItem('axonai_user')) } catch { return null }
  })
  const [loadingAuth, setLoadingAuth] = useState(() => !!localStorage.getItem('axonai_token'))

  // Verify stored token against live backend session on initial load
  useEffect(() => {
    const verifySession = async () => {
      const storedToken = localStorage.getItem('axonai_token')
      if (!storedToken) {
        setToken(null)
        setUser(null)
        setLoadingAuth(false)
        return
      }

      try {
        const res = await getMe()
        if (res.data) {
          setUser(res.data)
          localStorage.setItem('axonai_user', JSON.stringify(res.data))
        }
      } catch (err) {
        console.warn('Session verification failed, logging out:', err)
        localStorage.removeItem('axonai_token')
        localStorage.removeItem('axonai_user')
        setToken(null)
        setUser(null)
      } finally {
        setLoadingAuth(false)
      }
    }

    verifySession()
  }, [])

  const login = async (email, password) => {
    const data = await apiLogin(email, password)
    localStorage.setItem('axonai_token', data.access_token)
    setToken(data.access_token)

    if (data.user) {
      localStorage.setItem('axonai_user', JSON.stringify(data.user))
      setUser(data.user)
    } else {
      try {
        const meRes = await getMe()
        localStorage.setItem('axonai_user', JSON.stringify(meRes.data))
        setUser(meRes.data)
      } catch (e) {
        console.error('Failed to load student profile after login:', e)
      }
    }
    return data
  }

  const register = async (formData) => {
    return await apiRegister(formData)
  }

  const logout = () => {
    localStorage.removeItem('axonai_token')
    localStorage.removeItem('axonai_user')
    setToken(null)
    setUser(null)
  }

  const isAuth = !!token && !!user

  return (
    <AuthContext.Provider value={{ token, user, login, register, logout, isAuth, loadingAuth }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
