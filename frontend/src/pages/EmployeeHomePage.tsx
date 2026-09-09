import { Box, Button, Card, CardActionArea, CardContent, Stack, Typography } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'

export function EmployeeHomePage() {
  const { user, logout } = useAuth()

  return (
    <Box>
      <Stack direction={{ xs: 'column', sm: 'row' }} justifyContent="space-between" spacing={2} sx={{ mb: 3 }}>
        <Box>
          <Typography variant="h4" component="h1">
            Welcome, {user?.name}
          </Typography>
          <Typography color="text.secondary">
            Employee code: {user?.employee_code} · Role: {user?.role}
          </Typography>
        </Box>
        <Button variant="outlined" onClick={() => void logout()}>
          Sign out
        </Button>
      </Stack>

      <Stack direction={{ xs: 'column', md: 'row' }} spacing={2}>
        <Card sx={{ flex: 1 }}>
          <CardActionArea component={RouterLink} to="/employee/files">
            <CardContent>
              <Typography variant="h6">My Files</Typography>
              <Typography color="text.secondary">Browse and download company documents.</Typography>
            </CardContent>
          </CardActionArea>
        </Card>
        <Card sx={{ flex: 1 }}>
          <CardActionArea component={RouterLink} to="/employee/activity">
            <CardContent>
              <Typography variant="h6">Recent Activity</Typography>
              <Typography color="text.secondary">Your portal login and file activity.</Typography>
            </CardContent>
          </CardActionArea>
        </Card>
        <Card sx={{ flex: 1 }}>
          <CardContent>
            <Typography variant="h6">Account Information</Typography>
            <Typography color="text.secondary">{user?.email}</Typography>
          </CardContent>
        </Card>
      </Stack>
    </Box>
  )
}
