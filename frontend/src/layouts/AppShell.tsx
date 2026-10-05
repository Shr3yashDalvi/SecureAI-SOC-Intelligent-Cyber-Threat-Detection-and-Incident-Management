import { Box, Container, Link, Stack, Typography } from '@mui/material'
import { ReactNode } from 'react'
import { Link as RouterLink } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'

type AppShellProps = {
  children: ReactNode
}

export function AppShell({ children }: AppShellProps) {
  const { user } = useAuth()
  const socRole = user?.role && ['SECURITY_ANALYST', 'ADMIN', 'AUDITOR'].includes(user.role)

  return (
    <Box sx={{ minHeight: '100vh', py: { xs: 3, md: 6 } }}>
      <Container maxWidth="lg">
        <Typography
          component="p"
          sx={{
            letterSpacing: '0.08em',
            textTransform: 'uppercase',
            fontSize: 12,
            fontWeight: 700,
            color: 'primary.main',
            mb: 1,
          }}
        >
          SecureAI SOC
        </Typography>
        {socRole ? (
          <Stack direction="row" spacing={2} sx={{ mb: 2 }}>
            <Link component={RouterLink} to="/soc/alerts">
              Alerts
            </Link>
            <Link component={RouterLink} to="/soc/incidents">
              Incidents
            </Link>
          </Stack>
        ) : null}
        {children}
      </Container>
    </Box>
  )
}
