import { apiClient } from './client'

export type UserRecord = {
  id: number
  employee_code: string
  name: string
  email: string
  role: string | null
  is_active: boolean
  is_locked: boolean
}

export async function listUsers() {
  const { data } = await apiClient.get<UserRecord[]>('/users')
  return data
}

export async function lockUser(userId: number) {
  const { data } = await apiClient.post<UserRecord>(`/users/${userId}/lock`)
  return data
}

export async function unlockUser(userId: number) {
  const { data } = await apiClient.post<UserRecord>(`/users/${userId}/unlock`)
  return data
}
