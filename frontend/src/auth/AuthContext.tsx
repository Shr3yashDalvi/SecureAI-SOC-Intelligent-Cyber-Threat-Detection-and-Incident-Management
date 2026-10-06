import {
  createContext,
  ReactNode,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from 'react'
import { AuthUser, fetchMe, login as apiLogin, logout as apiLogout } from '../api/auth'

type AuthContextValue = {
  user: AuthUser | null
  loading: boolean
  login: (email: string, password: string) => Promise<AuthUser>
  logout: () => Promise<void>
  isAuthenticated: boolean
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined)

const ACCESS_KEY = 'secureai_access_token'
const REFRESH_KEY = 'secureai_refresh_token'
const DEVICE_KEY = 'secureai_device_id'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!sessionStorage.getItem(DEVICE_KEY)) {
      sessionStorage.setItem(DEVICE_KEY, 'OFFICE-LAPTOP-104')
    }
    const token = sessionStorage.getItem(ACCESS_KEY)
    if (!token) {
      setLoading(false)
      return
    }
    fetchMe()
      .then(setUser)
      .catch(() => {
        sessionStorage.removeItem(ACCESS_KEY)
        sessionStorage.removeItem(REFRESH_KEY)
        setUser(null)
      })
      .finally(() => setLoading(false))
  }, [])

  const login = useCallback(async (email: string, password: string) => {
    const deviceId = sessionStorage.getItem(DEVICE_KEY) ?? 'OFFICE-LAPTOP-104'
    const result = await apiLogin(email, password, deviceId)
    sessionStorage.setItem(ACCESS_KEY, result.access_token)
    sessionStorage.setItem(REFRESH_KEY, result.refresh_token)
    setUser(result.user)
    return result.user
  }, [])

  const logout = useCallback(async () => {
    const refresh = sessionStorage.getItem(REFRESH_KEY)
    try {
      await apiLogout(refresh)
    } catch {
      // Ignore logout network failures; clear local session anyway.
    }
    sessionStorage.removeItem(ACCESS_KEY)
    sessionStorage.removeItem(REFRESH_KEY)
    setUser(null)
  }, [])

  const value = useMemo(
    () => ({
      user,
      loading,
      login,
      logout,
      isAuthenticated: Boolean(user),
    }),
    [user, loading, login, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return ctx
}
