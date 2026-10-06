import { Alert, Button, Card, CardContent, Grid, Stack, Typography } from '@mui/material'
import { useEffect, useState } from 'react'
import { Link as RouterLink, useParams } from 'react-router-dom'
import { useAuth } from '../../auth/AuthContext'
import { acknowledgeAlert, AlertDetail, getAlert, modelValueLabel } from '../../api/soc'
import { LoadingState } from '../../components/common/LoadingState'
import { PageHeader } from '../../components/common/PageHeader'
import { StatusBadge } from '../../components/common/StatusBadge'
import { ShapFactors } from '../../components/ml/ShapFactors'
import { RiskComponents } from '../../components/risk/RiskComponents'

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
    return <LoadingState label="Loading alert" />
  }

  return (
    <Stack spacing={2}>
      <PageHeader
        kicker="Alert"
        title={alert.alert_code}
        subtitle={`${alert.employee_code ?? 'Unknown'} · ${alert.threat_type}`}
        action={<StatusBadge label={alert.risk_level ?? alert.severity} tone="risk" />}
      />
      <Grid container spacing={2}>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <RiskComponents
                finalRisk={alert.final_risk ?? alert.risk_score}
                riskLevel={alert.risk_level ?? alert.severity}
                mlScore={alert.ml_score}
                anomalyScore={alert.anomaly_score}
                ruleScore={alert.rule_score}
                behaviourScore={alert.behaviour_score}
                rfStatus={alert.rf_status}
                ifStatus={alert.if_status}
              />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={8}>
          <Card sx={{ mb: 2 }}>
            <CardContent>
              <Typography variant="h6">Threat summary</Typography>
              <Typography>Status: {alert.status}</Typography>
              <Typography>Calculation mode: {alert.calculation_mode ?? 'PRE_ML'}</Typography>
              <Typography>Supporting threats: {alert.supporting_threats.join(', ') || 'None'}</Typography>
            </CardContent>
          </Card>
          <Card sx={{ mb: 2 }}>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 1 }}>
                ML evidence
              </Typography>
              <Typography>Random Forest Result: {alert.rf_prediction ?? modelValueLabel(null, alert.rf_status)}</Typography>
              <Typography>Random Forest Status: {alert.rf_status ?? 'PRE-ML mode'}</Typography>
              <Typography>RF Model Version: {alert.rf_model_version ?? 'n/a'}</Typography>
              <Typography>Isolation Forest Status: {alert.if_status ?? 'PRE-ML mode'}</Typography>
              <Typography>IF Model Version: {alert.if_model_version ?? 'n/a'}</Typography>
            </CardContent>
          </Card>
          <Card>
            <CardContent>
              <ShapFactors factors={alert.shap_top_factors} />
            </CardContent>
          </Card>
        </Grid>
      </Grid>
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5}>
        {!readOnly ? (
          <Button variant="contained" onClick={() => void acknowledgeAlert(alert.id).then(setAlert)}>
            Acknowledge alert
          </Button>
        ) : null}
        {alert.incident_id ? (
          <Button component={RouterLink} to={`/soc/incidents/${alert.incident_id}`} variant="outlined">
            Open incident {alert.incident_code}
          </Button>
        ) : null}
      </Stack>
    </Stack>
  )
}
