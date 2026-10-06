import { Box, Container, Link, Stack, Typography } from '@mui/material'
import { ReactNode } from 'react'
import { Link as RouterLink } from 'react-router-dom'

export function PublicLayout({ children }: { children: ReactNode }) {
  return (
    <Box sx={{ minHeight: '100vh', py: { xs: 4, md: 8 } }}>
      <Container maxWidth="md">
        <Stack spacing={0.5} sx={{ mb: 4 }}>
          <Typography variant="overline" color="primary">
            SecureAI SOC
          </Typography>
          <Stack direction="row" spacing={2}>
            <Link component={RouterLink} to="/">
              Home
            </Link>
            <Link component={RouterLink} to="/login">
              Login
            </Link>
            <Link component={RouterLink} to="/system-status">
              System status
            </Link>
          </Stack>
        </Stack>
        {children}
      </Container>
    </Box>
  )
}
