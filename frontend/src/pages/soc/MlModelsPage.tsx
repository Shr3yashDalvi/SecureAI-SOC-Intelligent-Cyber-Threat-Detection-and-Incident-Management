import { useEffect, useState } from 'react'
import { Alert, Stack, Typography } from '@mui/material'
import { fetchMlStatus, MlStatus } from '../../api/ml'
import { LoadingState } from '../../components/common/LoadingState'
import { PageHeader } from '../../components/common/PageHeader'
import { ModelStatusCards } from '../../components/ml/ModelStatusCards'

export function MlModelsPage() {
  const [status, setStatus] = useState<MlStatus | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchMlStatus()
      .then(setStatus)
      .catch(() => setError('Unable to load model status.'))
  }, [])

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (status === null) {
    return <LoadingState label="Loading model status" />
  }

  return (
    <Stack spacing={2}>
      <PageHeader
        kicker="Intelligence"
        title="ML Models"
        subtitle={`Calculation mode: ${status.calculation_mode}. Artifact files are not exposed.`}
      />
      <ModelStatusCards status={status} />
      <Typography variant="body2" color="text.secondary">
        Random Forest is a supervised classifier. Isolation Forest is an unsupervised anomaly detector.
        SHAP is explainability, not a third model.
      </Typography>
    </Stack>
  )
}
