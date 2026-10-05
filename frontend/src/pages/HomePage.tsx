import { Button, Stack, Typography } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'

export function HomePage() {
  return (
    <Stack spacing={2}>
      <Typography variant="h3" component="h1" sx={{ fontWeight: 700 }}>
        SecureAI SOC
      </Typography>
      <Typography color="text.secondary">
        Demo company portal with PRE-ML detection. Analysts can investigate HIGH/CRITICAL alerts and
        incidents. Random Forest, Isolation Forest, and the full SOC dashboard are not implemented yet.
      </Typography>
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1}>
        <Button component={RouterLink} to="/login" variant="contained">
          Employee portal login
        </Button>
        <Button component={RouterLink} to="/soc/alerts" variant="outlined">
          SOC alerts
        </Button>
        <Button component={RouterLink} to="/system-status" variant="outlined">
          Open system status
        </Button>
      </Stack>
    </Stack>
  )
}
