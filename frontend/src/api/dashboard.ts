import { apiClient } from './client'

export type DashboardSummary = {
  critical_risks: number
  active_alerts: number
  open_incidents: number
  high_risk_users: number
  security_events_today: number
  total_users: number
  locked_accounts: number
}

export type DistributionItem = {
  name: string
  count: number
}

export type ActivityTrendItem = {
  date: string
  event_count: number
  high_risk_count: number
}

export type RecentSecurityEvent = {
  id: number
  event_id: string
  occurred_at: string
  event_type: string
  employee_code: string | null
  resource: string | null
  is_suspicious: boolean
}

export type HighRiskUser = {
  user_id: number
  employee_code: string
  risk_score: number
  risk_level: string
  primary_threat: string
  active_alerts: number
  open_incidents: number
}

export type SignalMonitor = {
  ml_score: number | null
  anomaly_score: number | null
  rule_score: number | null
  behaviour_score: number | null
  final_risk: number | null
  calculation_mode: string
}

export type DashboardOverview = {
  generated_at: string
  summary: DashboardSummary
  risk_distribution: DistributionItem[]
  threat_distribution: DistributionItem[]
  activity_trend: ActivityTrendItem[]
  recent_events: RecentSecurityEvent[]
  high_risk_users: HighRiskUser[]
  signal_monitor: SignalMonitor
  role_distribution: DistributionItem[]
}

export async function fetchDashboardOverview() {
  const { data } = await apiClient.get<DashboardOverview>('/dashboard/overview')
  return data
}
