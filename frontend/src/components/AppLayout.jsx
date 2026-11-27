import Sidebar from './Sidebar'
import TopBar from './TopBar'
import { useLayout } from '../context/LayoutContext'

export default function AppLayout({ children }) {
  const { sidebarCollapsed } = useLayout()

  return (
    <div className={`app-layout ${sidebarCollapsed ? 'sidebar-collapsed' : ''}`}>
      <Sidebar />
      <div className={`app-main-content ${sidebarCollapsed ? 'sidebar-collapsed' : ''}`}>
        <TopBar />
        <main>{children}</main>
      </div>
    </div>
  )
}
