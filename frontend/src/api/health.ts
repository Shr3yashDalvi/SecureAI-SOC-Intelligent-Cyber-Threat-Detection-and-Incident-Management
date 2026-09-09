import { apiClient } from './client'

export type HealthResponse = {
  status: string
}

export type DatabaseHealthResponse = {
  status: string
  database: string
}

export async function fetchHealth(): Promise<HealthResponse> {
  const { data } = await apiClient.get<HealthResponse>('/health')
  return data
}

export async function fetchDatabaseHealth(): Promise<DatabaseHealthResponse> {
  const { data } = await apiClient.get<DatabaseHealthResponse>('/health/database')
  return data
}
