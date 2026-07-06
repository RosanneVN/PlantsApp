import {
  useState,
  useEffect,
  useCallback,
  type ReactNode,
} from 'react'
import { setAccessToken } from '../lib/api'
import { AuthContext } from './useAuth'
import type { User, RegisterData } from '../types'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  const fetchUser = useCallback(async (token?: string) => {
    if (token) setAccessToken(token)
    try {
      const res = await fetch('/auth/me', {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
        credentials: 'include',
      })
      if (res.ok) {
        const userData = await res.json()
        setUser(userData)
        return true
      }
    } catch { /* user not logged in */ }
    return false
  }, [])

  useEffect(() => {
    (async () => {
      // Try to refresh the access token using the HttpOnly cookie
      try {
        const refreshRes = await fetch('/auth/refresh', {
          method: 'POST',
          credentials: 'include',
        })
        if (refreshRes.ok) {
          const { access_token } = await refreshRes.json()
          setAccessToken(access_token)
          await fetchUser(access_token)
        }
      } catch { /* refresh failed, user stays unauthenticated */ }
      setIsLoading(false)
    })()
  }, [fetchUser])

  const login = useCallback(async (username: string, password: string, rememberMe: boolean) => {
    const formData = new URLSearchParams()
    formData.append('username', username)
    formData.append('password', password)
    formData.append('remember_me', String(rememberMe))

    const res = await fetch('/auth/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: formData,
      credentials: 'include',
    })

    if (!res.ok) {
      let detail = 'Usuario o contraseña incorrectos'
      try {
        const body = await res.json()
        detail = body.detail || detail
      } catch { /* use default detail */ }
      throw new Error(detail)
    }

    const { access_token } = await res.json() as { access_token: string }
    setAccessToken(access_token)
    await fetchUser(access_token)
  }, [fetchUser])

  const register = useCallback(async (data: RegisterData) => {
    const res = await fetch('/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    })

    if (!res.ok) {
      let detail = 'Error al registrar'
      try {
        const body = await res.json()
        detail = body.detail || detail
      } catch { /* use default detail */ }
      throw new Error(detail)
    }
  }, [])

  const logout = useCallback(async () => {
    try {
      await fetch('/auth/logout', { method: 'POST', credentials: 'include' })
    } catch { /* ignore, clear local state anyway */ }
    setAccessToken(null)
    setUser(null)
  }, [])

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}


