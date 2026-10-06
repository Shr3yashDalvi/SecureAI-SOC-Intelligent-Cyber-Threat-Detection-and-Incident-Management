import { useEffect, useMemo, useState } from 'react'
import { Alert, Card, CardContent, MenuItem, Stack, TextField, Typography } from '@mui/material'
import { AuditRecord, listAuditLogs } from '../../api/audit'
import { EmptyState } from '../../components/common/EmptyState'
import { LoadingState } from '../../components/common/LoadingState'
import { PageHeader } from '../../components/common/PageHeader'

export function AuditorConsolePage() {
  const [rows, setRows] = useState<AuditRecord[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [action, setAction] = useState('ALL')
  const [resource, setResource] = useState('ALL')

  useEffect(() => {
    listAuditLogs()
      .then(setRows)
      .catch(() => setError('Unable to load audit records.'))
  }, [])

  const filtered = useMemo(
    () =>
      (rows ?? []).filter((row) => {
        const matchesAction = action === 'ALL' || row.action === action
        const matchesResource = resource === 'ALL' || row.resource_type === resource
        return matchesAction && matchesResource
      }),
    [rows, action, resource],
  )

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (rows === null) {
    return <LoadingState label="Loading audit console" />
  }

  return (
    <>
      <PageHeader
        kicker="Forensics"
        title="Auditor Console"
        subtitle="Read-only evidence, timestamps, actors, and incident history. Mutation controls are not shown."
      />
      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5}>
            <TextField select size="small" label="Action" value={action} onChange={(e) => setAction(e.target.value)}>
              {['ALL', ...Array.from(new Set(rows.map((row) => row.action)))].map((value) => (
                <MenuItem key={value} value={value}>
                  {value}
                </MenuItem>
              ))}
            </TextField>
            <TextField
              select
              size="small"
              label="Resource"
              value={resource}
              onChange={(e) => setResource(e.target.value)}
            >
              {['ALL', ...Array.from(new Set(rows.map((row) => row.resource_type)))].map((value) => (
                <MenuItem key={value} value={value}>
                  {value}
                </MenuItem>
              ))}
            </TextField>
          </Stack>
        </CardContent>
      </Card>
      {filtered.length === 0 ? (
        <EmptyState>No audit records match the selected filters.</EmptyState>
      ) : (
        <Stack spacing={1.5}>
          {filtered.map((row) => (
            <Card key={row.id}>
              <CardContent>
                <Typography fontWeight={700}>{row.action}</Typography>
                <Typography variant="body2" color="text.secondary">
                  {new Date(row.timestamp).toLocaleString()} · actor {row.actor_id ?? 'system'} · {row.resource_type}{' '}
                  {row.resource_id}
                </Typography>
              </CardContent>
            </Card>
          ))}
        </Stack>
      )}
    </>
  )
}
