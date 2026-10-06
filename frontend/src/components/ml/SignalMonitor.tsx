import { Box, LinearProgress, Stack, Typography } from '@mui/material'
import { SignalMonitor } from '../../api/dashboard'
import { modelValueLabel } from '../../api/soc'
import { riskColor } from '../../theme/tokens'

function SignalRow({ label, value }: { label: string; value: number | null }) {
  const numeric = value ?? 0
  return (
    <Stack spacing={0.6}>
      <Stack direction="row" justifyContent="space-between">
        <Typography variant="caption" color="text.secondary" letterSpacing="0.08em">
          {label}
        </Typography>
        <Typography fontWeight={750}>{modelValueLabel(value)}</Typography>
      </Stack>
      <LinearProgress
        variant="determinate"
        value={value === null ? 0 : Math.min(100, numeric)}
        sx={{
          height: 8,
          borderRadius: 99,
          bgcolor: 'rgba(255,255,255,.06)',
          '& .MuiLinearProgress-bar': {
            bgcolor: value === null ? 'text.disabled' : riskColor(numeric >= 91 ? 'CRITICAL' : numeric >= 76 ? 'HIGH' : numeric >= 51 ? 'MEDIUM' : numeric >= 26 ? 'LOW' : 'SAFE'),
          },
        }}
      />
    </Stack>
  )
}

export function SecuritySignalMonitor({ signal }: { signal: SignalMonitor }) {
  return (
    <Box>
      <Typography variant="subtitle1" fontWeight={700} sx={{ mb: 2 }}>
        Threat Signal Monitor
      </Typography>
      <Stack spacing={1.5}>
        <SignalRow label="ML" value={signal.ml_score} />
        <SignalRow label="ANOMALY" value={signal.anomaly_score} />
        <SignalRow label="RULES" value={signal.rule_score} />
        <SignalRow label="BEHAVIOUR" value={signal.behaviour_score} />
      </Stack>
      <Typography variant="caption" color="text.secondary" sx={{ mt: 1.5, display: 'block' }}>
        Latest assessment mode: {signal.calculation_mode}
      </Typography>
    </Box>
  )
}
