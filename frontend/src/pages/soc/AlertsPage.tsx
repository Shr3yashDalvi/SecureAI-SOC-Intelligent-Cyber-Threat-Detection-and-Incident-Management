import { Alert, CircularProgress, Link, Stack, Typography } from '@mui/material'
import { useEffect, useState } from 'react'
import { Link as RouterLink } from 'react-router-dom'
import { AlertSummary, listAlerts } from '../../api/soc'

export function AlertsPage() {
  const [rows, setRows] = useState<AlertSummary[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    listAlerts()
      .then(setRows)
      .catch(() => setError('Unable to load alerts.'))
  }, [])

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (rows === null) {
    return <CircularProgress aria-label="Loading alerts" />
  }
  if (rows.length === 0) {
    return <Typography>No security alerts yet.</Typography>
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h4" component="h1">
        Security Alerts
      </Typography>
      <Stack spacing={1} component="ul" sx={{ pl: 0, listStyle: 'none' }}>
        {rows.map((row) => (
          <Stack
            key={row.id}
            component="li"
            direction={{ xs: 'column', sm: 'row' }}
            spacing={1}
            justifyContent="space-between"
          >
            <Link component={RouterLink} to={`/soc/alerts/${row.id}`}>
              {row.alert_code}
            </Link>
            <Typography>{row.employee_code ?? 'Unknown user'}</Typography>
            <Typography>{row.threat_type}</Typography>
            <Typography>{row.risk_score}</Typography>
            <Typography>{row.severity}</Typography>
            <Typography>{row.status}</Typography>
            <Typography>{new Date(row.created_at).toLocaleString()}</Typography>
          </Stack>
        ))}
      </Stack>
    </Stack>
  )
}
