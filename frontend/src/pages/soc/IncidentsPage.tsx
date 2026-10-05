import { Alert, CircularProgress, Link, Stack, Typography } from '@mui/material'
import { useEffect, useState } from 'react'
import { Link as RouterLink } from 'react-router-dom'
import { IncidentSummary, listIncidents } from '../../api/soc'

export function IncidentsPage() {
  const [rows, setRows] = useState<IncidentSummary[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    listIncidents()
      .then(setRows)
      .catch(() => setError('Unable to load incidents.'))
  }, [])

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (rows === null) {
    return <CircularProgress aria-label="Loading incidents" />
  }
  if (rows.length === 0) {
    return <Typography>No incidents yet.</Typography>
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h4" component="h1">
        Incidents
      </Typography>
      <Stack spacing={1} component="ul" sx={{ pl: 0, listStyle: 'none' }}>
        {rows.map((row) => (
          <Stack key={row.id} component="li" spacing={0.5}>
            <Link component={RouterLink} to={`/soc/incidents/${row.id}`}>
              {row.incident_code}
            </Link>
            <Typography>{row.title}</Typography>
            <Typography>
              {row.threat_type} · {row.severity} · risk {row.risk_score} · {row.status}
            </Typography>
            <Typography>Assigned: {row.assigned_employee_code ?? 'Unassigned'}</Typography>
            <Typography>{new Date(row.created_at).toLocaleString()}</Typography>
          </Stack>
        ))}
      </Stack>
    </Stack>
  )
}
