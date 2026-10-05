import { CircularProgress, Typography } from '@mui/material'
import { ReactNode } from 'react'
import { Navigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'

type RequireRoleProps = {
  roles: string[]
  children: ReactNode
}

export function RequireRole({ roles, children }: RequireRoleProps) {
  const { user, loading, isAuthenticated } = useAuth()
  if (loading) {
    return <CircularProgress aria-label="Checking session" />
  }
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  if (!user?.role || !roles.includes(user.role)) {
    return (
      <Typography role="alert" color="error">
        Access denied. This SOC workspace is not available for your role.
      </Typography>
    )
  }
  return children
}
