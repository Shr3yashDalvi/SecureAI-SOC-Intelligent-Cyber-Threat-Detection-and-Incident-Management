import axios from 'axios'

const defaultBaseUrl =
  typeof window !== 'undefined'
    ? `http://${window.location.hostname}:8000/api/v1`
    : 'http://localhost:8000/api/v1'

const baseURL = import.meta.env.VITE_API_BASE_URL ?? defaultBaseUrl

export const apiClient = axios.create({
  baseURL,
  timeout: 15000,
  headers: {
    Accept: 'application/json',
  },
})

apiClient.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('secureai_access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  const deviceId = sessionStorage.getItem('secureai_device_id')
  if (deviceId) {
    config.headers['X-Device-Id'] = deviceId
  }
  return config
})
