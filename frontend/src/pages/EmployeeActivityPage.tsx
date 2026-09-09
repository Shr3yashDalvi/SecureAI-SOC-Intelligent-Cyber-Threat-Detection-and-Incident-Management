import { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import { ActivityItem, fetchMyActivity } from '../api/files'

export function EmployeeActivityPage() {
  const [items, setItems] = useState<ActivityItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchMyActivity()
      .then(setItems)
      .catch(() => setError('Unable to load activity.'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <Box>
      <Stack direction="row" justifyContent="space-between" sx={{ mb: 2 }}>
        <Typography variant="h4" component="h1">
          My Activity
        </Typography>
        <Button component={RouterLink} to="/employee">
          Back
        </Button>
      </Stack>

      {loading ? <CircularProgress aria-label="Loading activity" /> : null}
      {error ? <Alert severity="error">{error}</Alert> : null}
      {!loading && !error && items.length === 0 ? (
        <Alert severity="info">No recent portal activity.</Alert>
      ) : null}

      {items.length > 0 ? (
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>When</TableCell>
              <TableCell>Event</TableCell>
              <TableCell>Resource</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {items.map((item) => (
              <TableRow key={item.event_id}>
                <TableCell>{new Date(item.occurred_at).toLocaleString()}</TableCell>
                <TableCell>{item.event_type}</TableCell>
                <TableCell>{item.resource ?? '—'}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      ) : null}
    </Box>
  )
}
