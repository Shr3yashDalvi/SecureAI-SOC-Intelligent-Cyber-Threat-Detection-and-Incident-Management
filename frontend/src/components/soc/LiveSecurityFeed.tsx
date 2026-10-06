import { Stack, Typography } from '@mui/material'
import { RecentSecurityEvent } from '../../api/dashboard'
import { EmptyState } from '../common/EmptyState'

export function LiveSecurityFeed({ events }: { events: RecentSecurityEvent[] }) {
  if (events.length === 0) {
    return <EmptyState>No recent security events.</EmptyState>
  }
  return (
    <Stack spacing={1.25}>
      <Typography variant="caption" color="text.secondary">
        Polling snapshot from existing APIs. WebSockets are deferred.
      </Typography>
      {events.map((event) => (
        <Stack
          key={event.id}
          direction={{ xs: 'column', sm: 'row' }}
          spacing={1}
          justifyContent="space-between"
          sx={{ borderBottom: 1, borderColor: 'divider', pb: 1 }}
        >
          <Typography variant="caption" color="text.secondary" sx={{ minWidth: 150 }}>
            {new Date(event.occurred_at).toLocaleTimeString()}
          </Typography>
          <Typography fontWeight={700}>{event.event_type}</Typography>
          <Typography>{event.employee_code ?? 'Unknown'}</Typography>
        </Stack>
      ))}
    </Stack>
  )
}
