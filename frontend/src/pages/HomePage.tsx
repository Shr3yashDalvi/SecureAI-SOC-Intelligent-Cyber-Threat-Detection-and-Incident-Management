import { Typography } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import { Button, Stack } from '@mui/material'

export function HomePage() {
  return (
    <Stack spacing={2}>
      <Typography variant="h3" component="h1" sx={{ fontWeight: 700 }}>
        SecureAI SOC
      </Typography>
      <Typography color="text.secondary">
        Foundation build. Authentication, detection and the SOC dashboard arrive in later phases.
      </Typography>
      <Button component={RouterLink} to="/system-status" variant="contained">
        Open system status
      </Button>
    </Stack>
  )
}
