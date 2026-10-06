import { apiClient } from './client'

export type AuditRecord = {
  id: number
  actor_id: number | null
  action: string
  resource_type: string
  resource_id: string | null
  old_value: Record<string, unknown> | null
  new_value: Record<string, unknown> | null
  ip_address: string | null
  timestamp: string
}

export async function listAuditLogs(params?: {
  actor_id?: number
  action?: string
  resource_type?: string
}) {
  const { data } = await apiClient.get<AuditRecord[]>('/audit', { params })
  return data
}
