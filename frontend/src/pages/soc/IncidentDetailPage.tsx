import {
  Alert,
  Button,
  CircularProgress,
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
    return <CircularProgress aria-label="Loading incident" />
  }

  async function onNote(event: FormEvent) {
    event.preventDefault()
    if (incident === null) {
      return
    }
    const current = incident
    const created = await addIncidentNote(current.id, note)
    setIncident({ ...current, notes: [...current.notes, created] })
    setNote('')
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h4" component="h1">
        {incident.incident_code}
      </Typography>
      <Typography>{incident.title}</Typography>
      <Typography>Employee: {incident.employee_code ?? 'Unknown'}</Typography>
      <Typography>Threat: {incident.threat_type}</Typography>
      <Typography>
        Severity: {incident.severity} · Risk: {incident.risk_score}
      </Typography>
      <Typography>Status: {incident.status}</Typography>
      <Typography>Assigned analyst: {incident.assigned_employee_code ?? 'Unassigned'}</Typography>
      <Typography>Calculation mode: {incident.calculation_mode ?? 'PRE_ML'}</Typography>
      <Typography>Rule Score: {incident.rule_score ?? 'n/a'}</Typography>
      <Typography>Behaviour Score: {incident.behaviour_score ?? 'n/a'}</Typography>
      <Typography>
        ML Attack Score: {modelValueLabel(incident.ml_score, incident.rf_status)}
      </Typography>
      <Typography>
        Random Forest Result: {incident.rf_prediction ?? modelValueLabel(null, incident.rf_status)}
      </Typography>
      <Typography>Random Forest Status: {incident.rf_status ?? 'PRE-ML mode'}</Typography>
      <Typography>RF Model Version: {incident.rf_model_version ?? 'n/a'}</Typography>
      <Typography>
        Anomaly Risk: {modelValueLabel(incident.anomaly_score, incident.if_status)}
      </Typography>
      <Typography>Isolation Forest Status: {incident.if_status ?? 'PRE-ML mode'}</Typography>
      <Typography>IF Model Version: {incident.if_model_version ?? 'n/a'}</Typography>
      <Typography>
        Raw Anomaly Score:{' '}
        {incident.raw_anomaly_score === null ? 'n/a' : incident.raw_anomaly_score}
      </Typography>
      <Typography>Weighted Base Risk: {incident.base_risk ?? 'n/a'}</Typography>
      <Typography>Final Risk: {incident.final_risk ?? incident.risk_score}</Typography>
      <Typography>Supporting threats: {incident.supporting_threats.join(', ') || 'None'}</Typography>
      <Typography variant="h6">SHAP Top Factors</Typography>
      {incident.shap_top_factors.length === 0 ? (
        <Typography>Model unavailable / PRE-ML mode</Typography>
      ) : (
        <Stack component="ul" spacing={0.5} sx={{ pl: 2 }}>
          {incident.shap_top_factors.map((factor) => (
            <Typography component="li" key={factor.feature}>
              {factor.feature}: value {factor.value}, contribution {factor.contribution.toFixed(4)}
            </Typography>
          ))}
        </Stack>
      )}

      <Typography variant="h6">Timeline</Typography>
      <Stack spacing={0.5} component="ul" sx={{ pl: 2 }}>
        {incident.timeline.map((item, index) => (
          <Typography key={`${item.kind}-${index}`} component="li">
            {item.label}
            {item.count && item.count > 1 ? ` (${item.count})` : ''}
          </Typography>
        ))}
      </Stack>

      <Typography variant="h6">Investigation notes</Typography>
      {incident.notes.length === 0 ? <Typography>No notes yet.</Typography> : null}
      {incident.notes.map((row) => (
        <Typography key={row.id}>{row.body}</Typography>
      ))}

      {!readOnly ? (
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
          <TextField
            select
            label="Next status"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
          >
            {NEXT_STATUSES.map((value) => (
              <MenuItem key={value} value={value}>
                {value}
              </MenuItem>
            ))}
          </TextField>
          <Button
            variant="contained"
            onClick={() => {
              void updateIncidentStatus(incident.id, status).then(setIncident)
            }}
          >
            Update status
          </Button>
          <TextField
            select
            label="Recommended action"
            value={actionType}
            onChange={(e) => setActionType(e.target.value)}
          >
            {ACTIONS.map((value) => (
              <MenuItem key={value} value={value}>
                {value}
              </MenuItem>
            ))}
          </TextField>
          <Button
            variant="outlined"
            onClick={() => {
              void addIncidentAction(incident.id, actionType)
            }}
          >
            Record recommended action
          </Button>
        </Stack>
      ) : null}
    </Stack>
  )
}
