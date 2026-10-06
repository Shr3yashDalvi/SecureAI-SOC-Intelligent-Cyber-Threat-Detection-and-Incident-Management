import {
  Alert,
  Button,
  Card,
  CardContent,
  Grid,
  MenuItem,
  Stack,
  TextField,
  Typography,
} from '@mui/material'
import { FormEvent, useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { useAuth } from '../../auth/AuthContext'
import {
  addIncidentAction,
  addIncidentNote,
  assignIncident,
  getIncident,
  IncidentDetail,
  modelValueLabel,
  updateIncidentStatus,
} from '../../api/soc'
import { ConfirmDialog } from '../../components/common/ConfirmDialog'
import { LoadingState } from '../../components/common/LoadingState'
import { PageHeader } from '../../components/common/PageHeader'
import { StatusBadge } from '../../components/common/StatusBadge'
import { ShapFactors } from '../../components/ml/ShapFactors'
import { RiskComponents } from '../../components/risk/RiskComponents'
import { EventTimeline } from '../../components/timelines/EventTimeline'
import { IncidentWorkflow } from '../../components/timelines/IncidentWorkflow'

const NEXT_STATUSES = [
  'ASSIGNED',
  'UNDER_INVESTIGATION',
  'CONFIRMED_THREAT',
  'FALSE_POSITIVE',
  'CONTAINED',
  'RESOLVED',
  'CLOSED',
]

const ACTIONS = [
  'LOCK_ACCOUNT',
  'REVOKE_SESSIONS',
  'FORCE_PASSWORD_RESET',
  'BLOCK_IP',
  'RESTRICT_FILE_ACCESS',
  'ESCALATE_INCIDENT',
]

export function IncidentDetailPage() {
  const { id } = useParams()
  const { user } = useAuth()
  const [incident, setIncident] = useState<IncidentDetail | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [note, setNote] = useState('')
  const [status, setStatus] = useState('UNDER_INVESTIGATION')
  const [actionType, setActionType] = useState('LOCK_ACCOUNT')
  const [confirmOpen, setConfirmOpen] = useState(false)
  const readOnly = user?.role === 'AUDITOR'

  useEffect(() => {
    if (!id) {
      return
    }
    getIncident(Number(id))
      .then(setIncident)
      .catch(() => setError('Unable to load incident.'))
  }, [id])

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (incident === null) {
    return <LoadingState label="Loading incident" />
  }

  async function onNote(event: FormEvent) {
    event.preventDefault()
    if (!incident) {
      return
    }
    const created = await addIncidentNote(incident.id, note)
    setIncident({ ...incident, notes: [...incident.notes, created] })
    setNote('')
  }

  const attackTimeline = incident.timeline.filter((item) => item.kind === 'event' || item.kind === 'event_summary' || item.kind === 'rule')
  const workflowTimeline = incident.timeline.filter((item) => item.kind === 'alert' || item.kind === 'incident' || item.kind === 'risk')

  return (
    <Stack spacing={2}>
      <PageHeader
        kicker={incident.incident_code}
        title={incident.title}
        subtitle={`${incident.employee_code ?? 'Unknown'} · ${incident.threat_type}`}
        action={<StatusBadge label={incident.risk_level ?? incident.severity} tone="risk" />}
      />
      <Grid container spacing={2}>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <RiskComponents
                finalRisk={incident.final_risk ?? incident.risk_score}
                riskLevel={incident.risk_level ?? incident.severity}
                mlScore={incident.ml_score}
                anomalyScore={incident.anomaly_score}
                ruleScore={incident.rule_score}
                behaviourScore={incident.behaviour_score}
                rfStatus={incident.rf_status}
                ifStatus={incident.if_status}
              />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={8}>
          <Card sx={{ mb: 2 }}>
            <CardContent>
              <Typography variant="h6">Incident summary</Typography>
              <Typography>Status: {incident.status}</Typography>
              <Typography>Assigned analyst: {incident.assigned_employee_code ?? 'Unassigned'}</Typography>
              <Typography>Calculation mode: {incident.calculation_mode ?? 'PRE_ML'}</Typography>
              <Typography>Supporting threats: {incident.supporting_threats.join(', ') || 'None'}</Typography>
            </CardContent>
          </Card>
          <Card sx={{ mb: 2 }}>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 1 }}>
                ML evidence
              </Typography>
              <Typography>Random Forest Result: {incident.rf_prediction ?? modelValueLabel(null, incident.rf_status)}</Typography>
              <Typography>Random Forest Status: {incident.rf_status ?? 'PRE-ML mode'}</Typography>
              <Typography>RF Model Version: {incident.rf_model_version ?? 'n/a'}</Typography>
              <Typography>Isolation Forest Status: {incident.if_status ?? 'PRE-ML mode'}</Typography>
              <Typography>IF Model Version: {incident.if_model_version ?? 'n/a'}</Typography>
            </CardContent>
          </Card>
          <Card>
            <CardContent>
              <ShapFactors factors={incident.shap_top_factors} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 1.5 }}>
                Attack timeline
              </Typography>
              <EventTimeline items={attackTimeline} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <IncidentWorkflow status={incident.status} />
              <Typography variant="h6" sx={{ mt: 2, mb: 1 }}>
                Investigation timeline
              </Typography>
              <EventTimeline items={workflowTimeline} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6">Analyst notes</Typography>
              {incident.notes.length === 0 ? <Typography>No notes yet.</Typography> : null}
              {incident.notes.map((row) => (
                <Typography key={row.id}>{row.body}</Typography>
              ))}
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6">Response actions</Typography>
              {incident.actions.length === 0 ? <Typography>No recommended actions yet.</Typography> : null}
              {incident.actions.map((action) => (
                <Typography key={action.id}>
                  {action.action_type} · {action.status}
                </Typography>
              ))}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {!readOnly ? (
        <Card>
          <CardContent>
            <Stack spacing={2}>
              <Button
                variant="outlined"
                onClick={() => {
                  if (!user) {
                    return
                  }
                  void assignIncident(incident.id, user.id).then(setIncident)
                }}
              >
                Assign to me
              </Button>
              <Stack component="form" spacing={1} onSubmit={(event) => void onNote(event)}>
                <TextField
                  label="Investigation note"
                  value={note}
                  onChange={(e) => setNote(e.target.value)}
                  required
                />
                <Button type="submit" variant="contained">
                  Add note
                </Button>
              </Stack>
              <TextField select label="Next status" value={status} onChange={(e) => setStatus(e.target.value)}>
                {NEXT_STATUSES.map((value) => (
                  <MenuItem key={value} value={value}>
                    {value}
                  </MenuItem>
                ))}
              </TextField>
              <Button variant="contained" onClick={() => void updateIncidentStatus(incident.id, status).then(setIncident)}>
                Update status
              </Button>
              <TextField select label="Recommended action" value={actionType} onChange={(e) => setActionType(e.target.value)}>
                {ACTIONS.map((value) => (
                  <MenuItem key={value} value={value}>
                    {value}
                  </MenuItem>
                ))}
              </TextField>
              <Button variant="outlined" onClick={() => setConfirmOpen(true)}>
                Record recommended action
              </Button>
            </Stack>
          </CardContent>
        </Card>
      ) : null}
      <ConfirmDialog
        open={confirmOpen}
        title="Record recommended action"
        body={`Record ${actionType} as a recommended action. Sensitive execution still requires existing Admin approval or safe simulation.`}
        confirmLabel="Record action"
        onClose={() => setConfirmOpen(false)}
        onConfirm={() => {
          void addIncidentAction(incident.id, actionType)
          setConfirmOpen(false)
        }}
      />
    </Stack>
  )
}
