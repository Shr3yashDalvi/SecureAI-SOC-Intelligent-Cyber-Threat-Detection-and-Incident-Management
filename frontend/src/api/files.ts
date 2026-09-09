import { apiClient } from './client'

export type CompanyFileItem = {
  id: number
  name: string
  description: string | null
  sensitivity: string
  can_view: boolean
  can_download: boolean
  created_at: string
}

export type ActivityItem = {
  event_id: string
  event_type: string
  occurred_at: string
  resource: string | null
  metadata: Record<string, unknown>
}

export async function listFiles() {
  const { data } = await apiClient.get<CompanyFileItem[]>('/files')
  return data
}

export async function viewFile(fileId: number) {
  const { data } = await apiClient.get<CompanyFileItem>(`/files/${fileId}`)
  return data
}

export async function downloadFile(fileId: number, fileName: string) {
  const response = await apiClient.get(`/files/${fileId}/download`, {
    responseType: 'blob',
  })
  const url = window.URL.createObjectURL(response.data)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = fileName
  anchor.click()
  window.URL.revokeObjectURL(url)
}

export async function fetchMyActivity() {
  const { data } = await apiClient.get<ActivityItem[]>('/portal/activity')
  return data
}
