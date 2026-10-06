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
import { AlertSummary, listAlerts } from '../../api/soc'
import { EmptyState } from '../../components/common/EmptyState'
import { LoadingState } from '../../components/common/LoadingState'
import { PageHeader } from '../../components/common/PageHeader'
import { StatusBadge } from '../../components/common/StatusBadge'

export function AlertsPage() {
  const [rows, setRows] = useState<AlertSummary[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [risk, setRisk] = useState('ALL')
  const [threat, setThreat] = useState('ALL')
  const [status, setStatus] = useState('ALL')
  const [employee, setEmployee] = useState('')

  useEffect(() => {
    listAlerts()
      .then(setRows)
      .catch(() => setError('Unable to load alerts.'))
  }, [])

  const filtered = useMemo(
    () =>
      (rows ?? []).filter((row) => {
        const matchesRisk = risk === 'ALL' || row.severity === risk
        const matchesThreat = threat === 'ALL' || row.threat_type === threat
        const matchesStatus = status === 'ALL' || row.status === status
        const matchesEmployee =
          !employee || (row.employee_code ?? '').toLowerCase().includes(employee.toLowerCase())
        return matchesRisk && matchesThreat && matchesStatus && matchesEmployee
      }),
    [rows, risk, threat, status, employee],
  )

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (rows === null) {
    return <LoadingState label="Loading alerts" />
  }

  return (
    <>
      <PageHeader kicker="Monitor" title="Security Alerts" subtitle="Filter HIGH and CRITICAL cases without inventing extra counts." />
      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Stack direction={{ xs: 'column', md: 'row' }} spacing={1.5}>
            <TextField select size="small" label="Risk Level" value={risk} onChange={(e) => setRisk(e.target.value)}>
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
            <TextField select size="small" label="Status" value={status} onChange={(e) => setStatus(e.target.value)}>
              {['ALL', 'NEW', 'ACKNOWLEDGED', 'ESCALATED', 'CLOSED'].map((value) => (
                <MenuItem key={value} value={value}>
                  {value}
                </MenuItem>
              ))}
            </TextField>
            <TextField size="small" label="Employee" value={employee} onChange={(e) => setEmployee(e.target.value)} />
          </Stack>
        </CardContent>
      </Card>
      {filtered.length === 0 ? (
        <EmptyState>No active security alerts.</EmptyState>
      ) : (
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Alert ID</TableCell>
              <TableCell>Employee</TableCell>
              <TableCell>Primary Threat</TableCell>
              <TableCell>Risk Score</TableCell>
              <TableCell>Risk Level</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Created</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {filtered.map((row) => (
              <TableRow key={row.id} hover>
                <TableCell>
                  <Link component={RouterLink} to={`/soc/alerts/${row.id}`}>
                    {row.alert_code}
                  </Link>
                </TableCell>
                <TableCell>{row.employee_code ?? 'Unknown'}</TableCell>
                <TableCell>{row.threat_type}</TableCell>
                <TableCell>{row.risk_score}</TableCell>
                <TableCell>
                  <StatusBadge label={row.severity} tone="risk" />
                </TableCell>
                <TableCell>{row.status}</TableCell>
                <TableCell>{new Date(row.created_at).toLocaleString()}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </>
  )
}
