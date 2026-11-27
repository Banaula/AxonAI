import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import LoadingSpinner from './LoadingSpinner'

export default function ProtectedRoute({ children }) {
  const { isAuth, loadingAuth } = useAuth()
  const location = useLocation()

  if (loadingAuth) {
    return <LoadingSpinner label="Validating student session..." />
  }

  if (!isAuth) {
    return <Navigate to="/login" state={{ from: location }} replace />
  }

  return children
}
