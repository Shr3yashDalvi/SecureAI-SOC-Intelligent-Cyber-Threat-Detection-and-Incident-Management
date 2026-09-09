import { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  Stack,
  Typography,
} from '@mui/material'
import { fetchDatabaseHealth, fetchHealth } from '../api/health'

type ServiceState = 'loading' | 'connected' | 'error'

export function SystemStatusPage() {
  const [backend, setBackend] = useState<ServiceState>('loading')
  const [database, setDatabase] = useState<ServiceState>('loading')
  const [error, setError] = useState<string | null>(null)

  async function loadStatus() {
    setBackend('loading')
    setDatabase('loading')
    setError(null)

    try {
      const health = await fetchHealth()
      setBackend(health.status === 'ok' ? 'connected' : 'error')
    } catch {
      setBackend('error')
      setDatabase('error')
      setError('Unable to reach the FastAPI backend. Is it running on port 8000?')
      return
    }

    try {
      const dbHealth = await fetchDatabaseHealth()
      setDatabase(
        dbHealth.status === 'ok' && dbHealth.database === 'connected'
          ? 'connected'
          : 'error',
      )
    } catch {
      setDatabase('error')
      setError('Backend responded, but the database health check failed.')
    }
  }

  useEffect(() => {
    void loadStatus()
  }, [])

  return (
    <Stack spacing={3}>
      <Box>
        <Typography variant="h3" component="h1" sx={{ fontWeight: 700, mb: 1 }}>
          System status
        </Typography>
        <Typography color="text.secondary">
          Phase 2 connectivity check for React, FastAPI and PostgreSQL.
        </Typography>
      </Box>

      <Card variant="outlined">
        <CardContent>
          <Stack spacing={2}>
            <StatusRow label="Backend" state={backend} />
            <StatusRow label="Database" state={database} />
            <Button variant="contained" onClick={() => void loadStatus()}>
              Refresh
            </Button>
          </Stack>
        </CardContent>
      </Card>

      {error ? <Alert severity="error">{error}</Alert> : null}
    </Stack>
  )
}

function StatusRow({ label, state }: { label: string; state: ServiceState }) {
  const text =
    state === 'loading'
      ? 'Checking…'
      : state === 'connected'
        ? 'Connected'
        : 'Unavailable'

  return (
    <Stack direction="row" spacing={2} alignItems="center">
      <Typography sx={{ minWidth: 100, fontWeight: 600 }}>{label}</Typography>
      {state === 'loading' ? <CircularProgress size={18} /> : null}
      <Typography color={state === 'connected' ? 'success.main' : state === 'error' ? 'error.main' : 'text.secondary'}>
        {text}
      </Typography>
    </Stack>
  )
}
