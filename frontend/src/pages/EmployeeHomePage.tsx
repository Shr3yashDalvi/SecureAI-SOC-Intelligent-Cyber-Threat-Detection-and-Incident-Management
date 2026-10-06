import { Box, Button, Card, CardActionArea, CardContent, Chip, Grid, Stack, Typography } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { PageHeader } from '../components/common/PageHeader'

export function EmployeeHomePage() {
  const { user } = useAuth()
  const hour = new Date().getHours()
  const greeting = hour < 12 ? 'Good morning' : hour < 18 ? 'Good afternoon' : 'Good evening'

  return (
    <Box>
      <PageHeader
        kicker="Employee workspace"
        title={`${greeting}, ${user?.employee_code ?? user?.name}`}
        subtitle="A clean company portal for files, activity, and your own account."
      />
      <Grid container spacing={2}>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="overline" color="text.secondary">
                Profile
              </Typography>
              <Typography variant="h6">{user?.name}</Typography>
              <Typography color="text.secondary">{user?.email}</Typography>
              <Chip size="small" label={user?.role ?? 'EMPLOYEE'} sx={{ mt: 1.5 }} />
              <Typography variant="body2" sx={{ mt: 1.5 }}>
                Account status: {user?.is_locked ? 'Locked' : 'Active'}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardActionArea component={RouterLink} to="/employee/files">
              <CardContent>
                <Typography variant="overline" color="text.secondary">
                  Recent files
                </Typography>
                <Typography variant="h6">Company documents</Typography>
                <Typography color="text.secondary">
                  Policies, internal documents, and classified files you are allowed to access.
                </Typography>
              </CardContent>
            </CardActionArea>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardActionArea component={RouterLink} to="/employee/activity">
              <CardContent>
                <Typography variant="overline" color="text.secondary">
                  Recent activity
                </Typography>
                <Typography variant="h6">Your portal history</Typography>
                <Typography color="text.secondary">
                  Logins, file views, and downloads recorded for your account only.
                </Typography>
              </CardContent>
            </CardActionArea>
          </Card>
        </Grid>
      </Grid>
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5} sx={{ mt: 3 }}>
        <Button component={RouterLink} to="/employee/files" variant="contained">
          Open files
        </Button>
        <Button component={RouterLink} to="/employee/activity" variant="outlined">
          View activity
        </Button>
        <Button component={RouterLink} to="/employee/account" variant="outlined">
          Account
        </Button>
      </Stack>
    </Box>
  )
}
