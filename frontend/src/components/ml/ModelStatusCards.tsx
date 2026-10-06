import { Card, CardContent, Chip, Stack, Typography } from '@mui/material'
import { MlStatus } from '../../api/ml'

function ModelCard({
  title,
  status,
  version,
  details,
}: {
  title: string
  status: string
  version: string | null
  details: string[]
}) {
  const loaded = status === 'OK'
  return (
    <Card>
      <CardContent>
        <Stack spacing={1}>
          <Typography variant="h6">{title}</Typography>
          <Chip
            size="small"
            color={loaded ? 'success' : 'warning'}
            label={loaded ? 'LOADED' : 'UNAVAILABLE'}
          />
          <Typography color="text.secondary">Version: {version ?? 'n/a'}</Typography>
          {details.map((detail) => (
            <Typography key={detail} variant="body2">
              {detail}
            </Typography>
          ))}
        </Stack>
      </CardContent>
    </Card>
  )
}

export function ModelStatusCards({ status }: { status: MlStatus }) {
  return (
    <Stack direction={{ xs: 'column', md: 'row' }} spacing={2}>
      <ModelCard
        title="Random Forest"
        status={status.random_forest.status}
        version={status.random_forest.model_version}
        details={[
          `Trees: ${status.random_forest.trees ?? 'n/a'}`,
          `Feature count: ${status.random_forest.feature_count ?? 'n/a'}`,
        ]}
      />
      <ModelCard
        title="Isolation Forest"
        status={status.isolation_forest.status}
        version={status.isolation_forest.model_version}
        details={[
          `Feature count: ${status.isolation_forest.feature_count ?? 'n/a'}`,
          `Normalization: ${status.isolation_forest.normalization ?? 'n/a'}`,
        ]}
      />
    </Stack>
  )
}
