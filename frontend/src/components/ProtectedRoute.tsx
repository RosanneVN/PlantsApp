import { Navigate } from 'react-router-dom'
import { Loading } from 'animal-island-ui'
import { useAuth } from '../hooks/useAuth'

interface ProtectedRouteProps {
  children: React.ReactNode
}

export default function ProtectedRoute({ children }: ProtectedRouteProps) {
  const { isAuthenticated, isLoading } = useAuth()

  if (isLoading) return <Loading active />

  if (!isAuthenticated) return <Navigate to="/login" replace />

  return <>{children}</>
}
