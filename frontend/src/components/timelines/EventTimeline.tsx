import { Stack, Typography } from '@mui/material'
import { TimelineItem } from '../../api/soc'

export function EventTimeline({ items }: { items: TimelineItem[] }) {
  if (items.length === 0) {
    return <Typography color="text.secondary">No timeline evidence is available.</Typography>
  }
  return (
    <Stack spacing={1.5} component="ol" sx={{ m: 0, pl: 0, listStyle: 'none' }}>
      {items.map((item, index) => (
        <Stack
          key={`${item.kind}-${index}`}
          direction="row"
          spacing={2}
          sx={{ borderLeft: 2, borderColor: 'primary.main', pl: 2 }}
        >
          <Typography variant="caption" color="text.secondary" sx={{ minWidth: 140 }}>
            {item.occurred_at ? new Date(item.occurred_at).toLocaleString() : 'n/a'}
          </Typography>
          <Stack>
            <Typography fontWeight={700}>
              {item.label}
              {item.count && item.count > 1 ? ` (${item.count})` : ''}
            </Typography>
            {item.event_type && item.event_type !== item.label ? (
              <Typography variant="caption" color="text.secondary">
                {item.event_type}
              </Typography>
            ) : null}
          </Stack>
        </Stack>
      ))}
    </Stack>
  )
}
