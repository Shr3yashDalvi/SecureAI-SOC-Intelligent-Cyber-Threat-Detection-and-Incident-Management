import { Stack, Typography } from '@mui/material'
import { ReactNode } from 'react'

export function PageHeader({
  kicker,
  title,
  subtitle,
  action,
}: {
  kicker?: string
  title: string
  subtitle?: string
  action?: ReactNode
}) {
  return (
    <Stack
      direction={{ xs: 'column', sm: 'row' }}
      justifyContent="space-between"
      spacing={2}
      sx={{ mb: 3 }}
    >
      <Stack spacing={0.5}>
        {kicker ? (
          <Typography variant="overline" color="text.secondary">
            {kicker}
          </Typography>
        ) : null}
        <Typography variant="h4" component="h1">
          {title}
        </Typography>
        {subtitle ? (
          <Typography color="text.secondary">{subtitle}</Typography>
        ) : null}
      </Stack>
      {action}
    </Stack>
  )
}
