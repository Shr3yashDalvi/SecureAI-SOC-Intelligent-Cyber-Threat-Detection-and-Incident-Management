import { Box, Container, Typography } from '@mui/material'
import { ReactNode } from 'react'

type AppShellProps = {
  children: ReactNode
}

export function AppShell({ children }: AppShellProps) {
  return (
    <Box sx={{ minHeight: '100vh', py: { xs: 3, md: 6 } }}>
      <Container maxWidth="md">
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
        {children}
      </Container>
    </Box>
  )
}
