import { apiClient } from './client'

export type AlertSummary = {
  id: number
  alert_code: string
  event_id: number
  risk_assessment_id: number | null
  user_id: number | null
  employee_code: string | null
  threat_type: string
  risk_score: number
  severity: string
  status: string
  created_at: string
}

export type AlertDetail = AlertSummary & {
  calculation_mode: string | null
  rule_score: number | null
  behaviour_score: number | null
  ml_score: number | null
  anomaly_score: number | null
  rf_prediction: string | null
  rf_status: string | null
  rf_model_version: string | null
  if_status: string | null
  if_model_version: string | null
  raw_anomaly_score: number | null
  shap_top_factors: ShapFactor[]
  base_risk: number | null
  final_risk: number | null
  risk_level: string | null
  supporting_threats: string[]
  features: Record<string, unknown>
  incident_id: number | null
  incident_code: string | null
}

export type TimelineItem = {
  kind: string
  occurred_at: string | null
  label: string
  event_type: string | null
  count: number | null
  details: Record<string, unknown>
}

export type IncidentNote = {
  id: number
  incident_id: number
  author_id: number
  body: string
  created_at: string
}

export type IncidentAction = {
  id: number
  action_type: string
  status: string
  recommended_by: number
  created_at: string
}

export type IncidentSummary = {
  id: number
  incident_code: string
  alert_id: number
  title: string
  threat_type: string
  severity: string
  risk_score: number
  assigned_to: number | null
  assigned_employee_code: string | null
  status: string
  created_at: string
  employee_code: string | null
}

export type IncidentDetail = IncidentSummary & {
  description: string | null
  calculation_mode: string | null
  rule_score: number | null
  behaviour_score: number | null
  ml_score: number | null
  anomaly_score: number | null
  rf_prediction: string | null
  rf_status: string | null
  rf_model_version: string | null
  if_status: string | null
  if_model_version: string | null
  raw_anomaly_score: number | null
  shap_top_factors: ShapFactor[]
  base_risk: number | null
  final_risk: number | null
  risk_level: string | null
  supporting_threats: string[]
  features: Record<string, unknown>
  timeline: TimelineItem[]
  notes: IncidentNote[]
  actions: IncidentAction[]
  alert_code: string | null
  alert_status: string | null
}

export type ShapFactor = {
  feature: string
  value: number
  contribution: number
  direction: string
}

export async function listAlerts() {
  const { data } = await apiClient.get<AlertSummary[]>('/alerts')
  return data
}

export async function getAlert(id: number) {
  const { data } = await apiClient.get<AlertDetail>(`/alerts/${id}`)
  return data
}

export async function acknowledgeAlert(id: number) {
  const { data } = await apiClient.post<AlertDetail>(`/alerts/${id}/acknowledge`)
  return data
}

export async function listIncidents() {
  const { data } = await apiClient.get<IncidentSummary[]>('/incidents')
  return data
}

export async function getIncident(id: number) {
  const { data } = await apiClient.get<IncidentDetail>(`/incidents/${id}`)
  return data
}

export async function assignIncident(id: number, assignedTo: number) {
  const { data } = await apiClient.post<IncidentDetail>(`/incidents/${id}/assign`, {
    assigned_to: assignedTo,
  })
  return data
}

export async function addIncidentNote(id: number, body: string) {
  const { data } = await apiClient.post<IncidentNote>(`/incidents/${id}/notes`, { body })
  return data
}

export async function addIncidentAction(id: number, actionType: string) {
  const { data } = await apiClient.post<IncidentAction>(`/incidents/${id}/actions`, {
    action_type: actionType,
  })
  return data
}

export async function updateIncidentStatus(id: number, status: string) {
  const { data } = await apiClient.post<IncidentDetail>(`/incidents/${id}/status`, { status })
  return data
}

export function modelValueLabel(
  value: number | null | undefined,
  status?: string | null,
): string {
  if (value === null || value === undefined) {
    return status === 'ML_MODEL_UNAVAILABLE' ? 'Model unavailable' : 'PRE-ML mode'
  }
  return value.toFixed(2)
}
