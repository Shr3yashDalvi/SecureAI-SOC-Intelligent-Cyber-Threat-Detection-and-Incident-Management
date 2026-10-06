import { Chip, Stack, Typography } from '@mui/material'

const STEPS = [
  'NEW',
  'ASSIGNED',
  'UNDER_INVESTIGATION',
  'CONFIRMED_THREAT',
  'CONTAINED',
  'RESOLVED',
  'CLOSED',
]

export function IncidentWorkflow({ status }: { status: string }) {
  const alt = status === 'FALSE_POSITIVE'
  return (
    <Stack spacing={1}>
      <Typography variant="subtitle1" fontWeight={700}>
        Incident workflow
      </Typography>
      <Stack direction="row" flexWrap="wrap" gap={1}>
        {(alt ? ['UNDER_INVESTIGATION', 'FALSE_POSITIVE', 'CLOSED'] : STEPS).map((step) => (
          <Chip
            key={step}
            label={step.replace(/_/g, ' ')}
            color={step === status ? 'primary' : 'default'}
            variant={step === status ? 'filled' : 'outlined'}
          />
        ))}
      </Stack>
      <Typography variant="caption" color="text.secondary">
        Display only. Status changes still follow the existing Phase 8 state machine.
      </Typography>
    </Stack>
  )
}
