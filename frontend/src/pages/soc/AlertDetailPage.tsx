import { Alert, Button, CircularProgress, Stack, Typography } from '@mui/material'
import { useEffect, useState } from 'react'
import { Link as RouterLink, useParams } from 'react-router-dom'
import { useAuth } from '../../auth/AuthContext'
import { acknowledgeAlert, AlertDetail, getAlert, modelValueLabel } from '../../api/soc'

export function AlertDetailPage() {
  const { id } = useParams()
  const { user } = useAuth()
  const [alert, setAlert] = useState<AlertDetail | null>(null)
  const [error, setError] = useState<string | null>(null)
  const readOnly = user?.role === 'AUDITOR'

  useEffect(() => {
    if (!id) {
      return
    }
    getAlert(Number(id))
      .then(setAlert)
      .catch(() => setError('Unable to load alert.'))
  }, [id])

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (alert === null) {
    return <CircularProgress aria-label="Loading alert" />
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h4" component="h1">
        {alert.alert_code}
      </Typography>
      <Typography>Employee: {alert.employee_code ?? 'Unknown'}</Typography>
      <Typography>Primary threat: {alert.threat_type}</Typography>
      <Typography>
        Risk: {alert.risk_score} ({alert.risk_level ?? alert.severity})
      </Typography>
      <Typography>Calculation mode: {alert.calculation_mode ?? 'PRE_ML'}</Typography>
      <Typography>Supporting threats: {alert.supporting_threats.join(', ') || 'None'}</Typography>
      <Typography>Rule Score: {alert.rule_score ?? 'n/a'}</Typography>
      <Typography>Behaviour Score: {alert.behaviour_score ?? 'n/a'}</Typography>
      <Typography>ML Attack Score: {modelValueLabel(alert.ml_score, alert.rf_status)}</Typography>
      <Typography>Random Forest Result: {alert.rf_prediction ?? modelValueLabel(null, alert.rf_status)}</Typography>
      <Typography>Random Forest Status: {alert.rf_status ?? 'PRE-ML mode'}</Typography>
      <Typography>RF Model Version: {alert.rf_model_version ?? 'n/a'}</Typography>
      <Typography>Anomaly Risk: {modelValueLabel(alert.anomaly_score, alert.if_status)}</Typography>
      <Typography>Isolation Forest Status: {alert.if_status ?? 'PRE-ML mode'}</Typography>
      <Typography>IF Model Version: {alert.if_model_version ?? 'n/a'}</Typography>
      <Typography>
        Raw Anomaly Score: {alert.raw_anomaly_score === null ? 'n/a' : alert.raw_anomaly_score}
      </Typography>
      <Typography>Weighted Base Risk: {alert.base_risk ?? 'n/a'}</Typography>
      <Typography>Final Risk: {alert.final_risk ?? alert.risk_score}</Typography>
      <Typography variant="h6">SHAP Top Factors</Typography>
      {alert.shap_top_factors.length === 0 ? (
        <Typography>Model unavailable / PRE-ML mode</Typography>
      ) : (
        <Stack component="ul" spacing={0.5} sx={{ pl: 2 }}>
          {alert.shap_top_factors.map((factor) => (
            <Typography component="li" key={factor.feature}>
              {factor.feature}: value {factor.value}, contribution {factor.contribution.toFixed(4)}
            </Typography>
          ))}
        </Stack>
      )}
      <Typography>Status: {alert.status}</Typography>
      {!readOnly ? (
        <Button
          variant="contained"
          onClick={() => {
            void acknowledgeAlert(alert.id).then(setAlert)
          }}
        >
          Acknowledge alert
        </Button>
      ) : null}
      {alert.incident_id ? (
        <Button component={RouterLink} to={`/soc/incidents/${alert.incident_id}`}>
          Open incident {alert.incident_code}
        </Button>
      ) : null}
    </Stack>
  )
}
