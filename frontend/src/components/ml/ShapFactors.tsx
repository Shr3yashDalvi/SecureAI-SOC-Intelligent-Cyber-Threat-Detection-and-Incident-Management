import { Stack, Typography } from '@mui/material'
import { ShapFactor } from '../../api/soc'

export function ShapFactors({ factors }: { factors: ShapFactor[] }) {
  if (factors.length === 0) {
    return <Typography>Model unavailable / PRE-ML mode</Typography>
  }
  return (
    <Stack spacing={1.25}>
      <Typography variant="subtitle1" fontWeight={700}>
        Top factors influencing the model prediction
      </Typography>
      <Typography variant="body2" color="text.secondary">
        SHAP values describe contribution to this Random Forest prediction. They do not establish
        real-world causality.
      </Typography>
      {factors.map((factor) => {
        const up = factor.contribution >= 0
        return (
          <Stack
            key={factor.feature}
            direction="row"
            justifyContent="space-between"
            sx={{ borderBottom: 1, borderColor: 'divider', pb: 0.75 }}
          >
            <Typography>
              {factor.feature} ({factor.value})
            </Typography>
            <Typography color={up ? 'error.main' : 'success.main'} fontWeight={700}>
              {up ? '↑' : '↓'} {factor.contribution.toFixed(4)}
            </Typography>
          </Stack>
        )
      })}
    </Stack>
  )
}
