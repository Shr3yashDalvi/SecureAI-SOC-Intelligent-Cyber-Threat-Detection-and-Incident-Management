import { Button, Stack, Typography } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'

export function HomePage() {
  return (
    <Stack spacing={2}>
      <Typography variant="h3" component="h1" sx={{ fontWeight: 700 }}>
        SecureAI SOC
      </Typography>
      <Typography color="text.secondary">
        Intelligent cyber threat detection and incident management. Employees use a light company
        portal. Analysts, admins, and auditors use a dark SOC workspace with live-looking dashboards,
        alerts, incidents, and ML evidence.
      </Typography>
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1}>
        <Button component={RouterLink} to="/login" variant="contained">
          Employee portal login
        </Button>
        <Button component={RouterLink} to="/soc" variant="outlined">
          SOC command center
        </Button>
        <Button component={RouterLink} to="/system-status" variant="outlined">
          Open system status
        </Button>
      </Stack>
    </Stack>
  )
}
