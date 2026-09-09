import { Navigate } from 'react-router-dom'
import { CircularProgress } from '@mui/material'
import { ReactNode } from 'react'
import { useAuth } from '../auth/AuthContext'

export function RequireAuth({ children }: { children: ReactNode }) {
  const { isAuthenticated, loading } = useAuth()
  if (loading) {
    return <CircularProgress aria-label="Checking session" />
  }
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  return children
}
