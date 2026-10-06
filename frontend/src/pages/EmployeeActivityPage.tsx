import { useEffect, useState } from 'react'
import { Alert, Box, Card, CardContent, Stack, Typography } from '@mui/material'
import { ActivityItem, fetchMyActivity } from '../api/files'
import { EmptyState } from '../components/common/EmptyState'
import { LoadingState } from '../components/common/LoadingState'
import { PageHeader } from '../components/common/PageHeader'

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
      <PageHeader
        kicker="History"
        title="My Activity"
        subtitle="Only your own portal events are shown. Detection details stay in the SOC workspace."
      />
      {loading ? <LoadingState label="Loading activity" /> : null}
      {error ? <Alert severity="error">{error}</Alert> : null}
      {!loading && !error && items.length === 0 ? (
        <EmptyState>No recent portal activity.</EmptyState>
      ) : null}
      <Stack spacing={1.5}>
        {items.map((item) => (
          <Card key={item.event_id}>
            <CardContent>
              <Typography variant="caption" color="text.secondary">
                {new Date(item.occurred_at).toLocaleString()}
              </Typography>
              <Typography variant="h6">{item.event_type}</Typography>
              <Typography color="text.secondary">{item.resource ?? 'Portal'}</Typography>
            </CardContent>
          </Card>
        ))}
      </Stack>
    </Box>
  )
}
