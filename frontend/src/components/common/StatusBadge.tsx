import { Chip } from '@mui/material'
import { riskColor } from '../../theme/tokens'

type StatusBadgeProps = {
  label: string
  tone?: 'default' | 'risk' | 'success' | 'warning' | 'error' | 'info'
}

export function StatusBadge({ label, tone = 'default' }: StatusBadgeProps) {
  if (tone === 'risk') {
    return (
      <Chip
        size="small"
        label={label}
        sx={{
          bgcolor: `${riskColor(label)}22`,
          color: riskColor(label),
          border: `1px solid ${riskColor(label)}55`,
          fontWeight: 750,
        }}
      />
    )
  }
  const color =
    tone === 'success'
      ? 'success'
      : tone === 'warning'
        ? 'warning'
        : tone === 'error'
          ? 'error'
          : tone === 'info'
            ? 'info'
            : 'default'
  return <Chip size="small" color={color} label={label} />
}
