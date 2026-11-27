import { createContext, useContext, useState, useEffect } from 'react'
import { useLocation } from 'react-router-dom'

const LayoutContext = createContext({
  sidebarCollapsed: false,
  toggleSidebar: () => {},
  setSidebarCollapsed: () => {},
  theme: 'dark',
  toggleTheme: () => {},
  setTheme: () => {},
})

export function LayoutProvider({ children }) {
  const location = useLocation()
  // Default to collapsed when entering tutor for clean focus mode
  const [sidebarCollapsed, setSidebarCollapsed] = useState(() => {
    return window.location.pathname.startsWith('/tutor')
  })

  const [theme, setTheme] = useState(() => {
    const saved = localStorage.getItem('axonai_theme')
    return saved === 'light' ? 'light' : 'dark'
  })

  // Apply theme attribute to document root
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('axonai_theme', theme)
  }, [theme])

  // When navigating to /tutor, auto-collapse sidebar to maximize focus workspace
  useEffect(() => {
    if (location.pathname.startsWith('/tutor')) {
      setSidebarCollapsed(true)
    }
  }, [location.pathname])

  const toggleSidebar = () => setSidebarCollapsed(prev => !prev)
  const toggleTheme = () => setTheme(prev => (prev === 'dark' ? 'light' : 'dark'))

  return (
    <LayoutContext.Provider value={{
      sidebarCollapsed,
      toggleSidebar,
      setSidebarCollapsed,
      theme,
      toggleTheme,
      setTheme
    }}>
      {children}
    </LayoutContext.Provider>
  )
}

export const useLayout = () => useContext(LayoutContext)
