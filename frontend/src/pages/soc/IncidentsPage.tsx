import { useEffect, useMemo, useState } from 'react'
import {
  Alert,
  Card,
  CardContent,
  Link,
  MenuItem,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  TextField,
} from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import { IncidentSummary, listIncidents } from '../../api/soc'
import { EmptyState } from '../../components/common/EmptyState'
import { LoadingState } from '../../components/common/LoadingState'
import { PageHeader } from '../../components/common/PageHeader'
import { StatusBadge } from '../../components/common/StatusBadge'

export function IncidentsPage() {
  const [rows, setRows] = useState<IncidentSummary[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [status, setStatus] = useState('ALL')
  const [risk, setRisk] = useState('ALL')
  const [threat, setThreat] = useState('ALL')
  const [assignment, setAssignment] = useState('ALL')

  useEffect(() => {
    listIncidents()
      .then(setRows)
      .catch(() => setError('Unable to load incidents.'))
  }, [])

  const filtered = useMemo(
    () =>
      (rows ?? []).filter((row) => {
        const matchesStatus = status === 'ALL' || row.status === status
        const matchesRisk = risk === 'ALL' || row.severity === risk
        const matchesThreat = threat === 'ALL' || row.threat_type === threat
        const matchesAssignment =
          assignment === 'ALL' ||
          (assignment === 'UNASSIGNED' && !row.assigned_employee_code) ||
          row.assigned_employee_code === assignment
        return matchesStatus && matchesRisk && matchesThreat && matchesAssignment
      }),
    [rows, status, risk, threat, assignment],
  )

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (rows === null) {
    return <LoadingState label="Loading incidents" />
  }

  return (
    <>
      <PageHeader kicker="Monitor" title="Incidents" subtitle="Investigate HIGH and CRITICAL cases through the existing workflow." />
      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Stack direction={{ xs: 'column', md: 'row' }} spacing={1.5}>
            <TextField select size="small" label="Status" value={status} onChange={(e) => setStatus(e.target.value)}>
              {['ALL', 'NEW', 'ASSIGNED', 'UNDER_INVESTIGATION', 'CONFIRMED_THREAT', 'FALSE_POSITIVE', 'CONTAINED', 'RESOLVED', 'CLOSED'].map(
                (value) => (
                  <MenuItem key={value} value={value}>
                    {value}
                  </MenuItem>
                ),
              )}
            </TextField>
            <TextField select size="small" label="Risk" value={risk} onChange={(e) => setRisk(e.target.value)}>
              {['ALL', 'HIGH', 'CRITICAL'].map((value) => (
                <MenuItem key={value} value={value}>
                  {value}
                </MenuItem>
              ))}
            </TextField>
            <TextField select size="small" label="Threat" value={threat} onChange={(e) => setThreat(e.target.value)} sx={{ minWidth: 240 }}>
              {['ALL', ...Array.from(new Set(rows.map((row) => row.threat_type)))].map((value) => (
                <MenuItem key={value} value={value}>
                  {value}
                </MenuItem>
              ))}
            </TextField>
            <TextField select size="small" label="Assignment" value={assignment} onChange={(e) => setAssignment(e.target.value)}>
              {['ALL', 'UNASSIGNED', ...Array.from(new Set(rows.map((row) => row.assigned_employee_code).filter(Boolean)))].map(
                (value) => (
                  <MenuItem key={String(value)} value={String(value)}>
                    {String(value)}
                  </MenuItem>
                ),
              )}
            </TextField>
          </Stack>
        </CardContent>
      </Card>
      {filtered.length === 0 ? (
        <EmptyState>No incidents currently require investigation.</EmptyState>
      ) : (
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Incident ID</TableCell>
              <TableCell>Employee</TableCell>
              <TableCell>Primary Threat</TableCell>
              <TableCell>Risk</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Assigned analyst</TableCell>
              <TableCell>Created</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {filtered.map((row) => (
              <TableRow key={row.id} hover>
                <TableCell>
                  <Link component={RouterLink} to={`/soc/incidents/${row.id}`}>
                    {row.incident_code}
                  </Link>
                </TableCell>
                <TableCell>{row.employee_code ?? 'Unknown'}</TableCell>
                <TableCell>{row.threat_type}</TableCell>
                <TableCell>
                  <StatusBadge label={row.severity} tone="risk" /> {row.risk_score}
                </TableCell>
                <TableCell>{row.status}</TableCell>
                <TableCell>{row.assigned_employee_code ?? 'Unassigned'}</TableCell>
                <TableCell>{new Date(row.created_at).toLocaleString()}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </>
  )
}
