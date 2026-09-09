import { apiClient } from './client'

export type AuthUser = {
  id: number
  employee_code: string
  name: string
  email: string
  role: string | null
  is_active: boolean
  is_locked: boolean
}

export type TokenResponse = {
  access_token: string
  token_type: string
  expires_in: number
  refresh_token: string
  user: AuthUser
}

export async function login(email: string, password: string, deviceId?: string) {
  const { data } = await apiClient.post<TokenResponse>('/auth/login', {
    email,
    password,
    device_id: deviceId ?? 'OFFICE-LAPTOP-104',
    city: 'Pune',
    country: 'India',
  })
  return data
}

export async function fetchMe() {
  const { data } = await apiClient.get<AuthUser>('/auth/me')
  return data
}

export async function logout(refreshToken: string | null) {
  await apiClient.post('/auth/logout', { refresh_token: refreshToken })
}
