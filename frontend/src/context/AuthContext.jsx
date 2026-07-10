import { createContext, useContext, useState, useEffect, useCallback, useRef } from 'react'
import { authAPI, userAPI, setLoginFlow } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const isLoggedIn = useRef(false)

  const checkAuth = useCallback(async () => {
    try {
      const { data } = await authAPI.verify()

      if (data.valid) {
        const userRes = await userAPI.getMe()
        setUser(userRes.data)
        setIsAuthenticated(true)
        isLoggedIn.current = true
      } else if (!isLoggedIn.current) {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        setUser(null)
        setIsAuthenticated(false)
      }
    } catch {
      if (!isLoggedIn.current) {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        setUser(null)
        setIsAuthenticated(false)
      }
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    if (window.location.pathname === '/auth/callback') {
      setLoading(false)
      return
    }
    checkAuth()
  }, [checkAuth])

  const loginWithTokens = useCallback(async (accessToken, refreshToken) => {
    // Tell the interceptor not to hard-redirect during login
    setLoginFlow(true)

    localStorage.setItem('access_token', accessToken)
    if (refreshToken) {
      localStorage.setItem('refresh_token', refreshToken)
    }
    isLoggedIn.current = true

    try {
      const { data } = await userAPI.getMe()
      setUser(data)
      setIsAuthenticated(true)
      return true
    } catch {
      // Even if /users/me fails, the token is valid (backend just issued it)
      // Set authenticated so ProtectedRoute allows through; user data loads later
      setIsAuthenticated(true)
      return true
    } finally {
      setLoading(false)
      setLoginFlow(false)
    }
  }, [])

  const logout = useCallback(async () => {
    try {
      await authAPI.logout()
    } catch {
      // Continue with local cleanup
    } finally {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      setUser(null)
      setIsAuthenticated(false)
      isLoggedIn.current = false
    }
  }, [])

  const logoutAll = useCallback(async () => {
    try {
      await authAPI.logout(true)
    } catch {
      // Continue with local cleanup
    } finally {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      setUser(null)
      setIsAuthenticated(false)
      isLoggedIn.current = false
    }
  }, [])

  const refreshUser = useCallback(async () => {
    try {
      const { data } = await userAPI.getMe()
      setUser(data)
    } catch {
      // Silently fail
    }
  }, [])

  const value = {
    user,
    loading,
    isAuthenticated,
    loginWithTokens,
    logout,
    logoutAll,
    refreshUser,
    checkAuth,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

export default AuthContext
