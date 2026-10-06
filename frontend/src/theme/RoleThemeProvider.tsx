import { Box, CssBaseline, ThemeProvider } from '@mui/material'
import { ReactNode } from 'react'
import { useAuth } from '../auth/AuthContext'
import { employeeTheme } from './employeeTheme'
import { socTheme } from './socTheme'

export const DARK_ROLES = ['SECURITY_ANALYST', 'ADMIN', 'AUDITOR']

export function themeModeForRole(role?: string | null): 'light' | 'dark' {
  return role && DARK_ROLES.includes(role) ? 'dark' : 'light'
}

export function RoleThemeProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth()
  const mode = themeModeForRole(user?.role)

  return (
    <ThemeProvider theme={mode === 'dark' ? socTheme : employeeTheme}>
      <CssBaseline />
      <Box data-role-theme={mode} sx={{ display: 'contents' }}>
        {children}
      </Box>
    </ThemeProvider>
  )
}
