import { apiClient } from './client'

export type ModelStatusBlock = {
  status: string
  model_version: string | null
  model_type?: string | null
  feature_count?: number | null
  trees?: number | null
  normalization?: string | null
  error?: string | null
}

export type MlStatus = {
  calculation_mode: string
  random_forest: ModelStatusBlock
  isolation_forest: ModelStatusBlock
}

export type ModelRecord = {
  id: number
  name: string
  model_type: string
  created_at: string
  is_active: boolean
  metadata: Record<string, unknown>
}

export async function fetchMlStatus() {
  const { data } = await apiClient.get<MlStatus>('/ml/status')
  return data
}

export async function fetchMlModels() {
  const { data } = await apiClient.get<ModelRecord[]>('/ml/models')
  return data
}
