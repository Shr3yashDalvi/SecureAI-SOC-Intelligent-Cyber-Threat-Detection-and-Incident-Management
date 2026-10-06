import {
  AppBar,
  Avatar,
  Box,
  Button,
  Container,
  Stack,
  Toolbar,
  Typography,
} from '@mui/material'
import { ReactNode } from 'react'
import { Link as RouterLink, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'

const links = [
  { label: 'Home', to: '/employee' },
  { label: 'Files', to: '/employee/files' },
  { label: 'Activity', to: '/employee/activity' },
  { label: 'Account', to: '/employee/account' },
]

export function EmployeeLayout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()

  return (
    <Box sx={{ minHeight: '100vh', bgcolor: 'background.default' }}>
      <AppBar
        position="sticky"
        color="inherit"
        elevation={0}
        sx={{ borderBottom: 1, borderColor: 'divider', bgcolor: 'rgba(255,255,255,.94)' }}
      >
        <Container maxWidth="xl">
          <Toolbar disableGutters sx={{ minHeight: 68, gap: 3 }}>
            <Stack direction="row" alignItems="center" spacing={1.25} sx={{ mr: 'auto' }}>
              <Box
                sx={{
                  width: 34,
                  height: 34,
                  borderRadius: 2,
                  display: 'grid',
                  placeItems: 'center',
                  bgcolor: 'primary.main',
                  color: 'primary.contrastText',
                  fontWeight: 800,
                }}
              >
                S
              </Box>
              <Box>
                <Typography fontWeight={750} lineHeight={1.05}>
                  SecureAI
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Employee Workspace
                </Typography>
              </Box>
            </Stack>
            <Stack
              component="nav"
              direction="row"
              spacing={0.5}
              sx={{ display: { xs: 'none', md: 'flex' } }}
            >
              {links.map((link) => {
                const active =
                  link.to === '/employee'
                    ? location.pathname === link.to
                    : location.pathname.startsWith(link.to)
                return (
                  <Button
                    key={link.to}
                    component={RouterLink}
                    to={link.to}
                    color={active ? 'primary' : 'inherit'}
                    variant={active ? 'contained' : 'text'}
                    size="small"
                  >
                    {link.label}
                  </Button>
                )
              })}
            </Stack>
            <Stack direction="row" alignItems="center" spacing={1.25}>
              <Avatar sx={{ width: 34, height: 34, bgcolor: 'secondary.main', fontSize: 13 }}>
                {user?.name
                  .split(' ')
                  .map((part) => part[0])
                  .join('')
                  .slice(0, 2)}
              </Avatar>
              <Box sx={{ display: { xs: 'none', sm: 'block' } }}>
                <Typography variant="body2" fontWeight={650}>
                  {user?.name}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  {user?.employee_code}
                </Typography>
              </Box>
              <Button
                color="inherit"
                size="small"
                onClick={() => {
                  void logout().then(() => navigate('/login'))
                }}
              >
                Sign out
              </Button>
            </Stack>
          </Toolbar>
        </Container>
      </AppBar>
      <Container component="main" maxWidth="xl" sx={{ py: { xs: 3, md: 5 } }}>
        {children}
      </Container>
    </Box>
  )
}
