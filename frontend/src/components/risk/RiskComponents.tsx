import { Box, LinearProgress, Stack, Typography } from '@mui/material'
import { riskColor } from '../../theme/tokens'
import { modelValueLabel } from '../../api/soc'

export function RiskComponents({
  finalRisk,
  riskLevel,
  mlScore,
  anomalyScore,
  ruleScore,
  behaviourScore,
  rfStatus,
  ifStatus,
}: {
  finalRisk: number | null
  riskLevel: string | null
  mlScore: number | null
  anomalyScore: number | null
  ruleScore: number | null
  behaviourScore: number | null
  rfStatus?: string | null
  ifStatus?: string | null
}) {
  const rows = [
    { label: 'ML Attack Score', value: mlScore, status: rfStatus },
    { label: 'Anomaly Risk', value: anomalyScore, status: ifStatus },
    { label: 'Rule Score', value: ruleScore },
    { label: 'Behaviour Score', value: behaviourScore },
  ]
  return (
    <Stack spacing={2}>
      <Box
        sx={{
          border: 1,
          borderColor: 'divider',
          borderRadius: 2,
          p: 2.5,
          textAlign: 'center',
        }}
      >
        <Typography variant="overline" color="text.secondary">
          Final Risk
        </Typography>
        <Typography variant="h2" fontWeight={800} sx={{ color: riskColor(riskLevel) }}>
          {finalRisk ?? 'n/a'}
        </Typography>
        <Typography fontWeight={750}>{riskLevel ?? 'UNKNOWN'}</Typography>
      </Box>
      {rows.map((row) => (
        <Stack key={row.label} spacing={0.5}>
          <Stack direction="row" justifyContent="space-between">
            <Typography variant="body2">{row.label}</Typography>
            <Typography fontWeight={700}>{modelValueLabel(row.value, row.status)}</Typography>
          </Stack>
          <LinearProgress
            variant="determinate"
            value={row.value ?? 0}
            sx={{
              height: 7,
              borderRadius: 99,
              '& .MuiLinearProgress-bar': {
                bgcolor: row.value == null ? 'text.disabled' : riskColor(riskLevel),
              },
            }}
          />
        </Stack>
      ))}
    </Stack>
  )
}
