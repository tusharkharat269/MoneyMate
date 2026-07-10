import { useEffect, useState, useRef } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function AuthCallback() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { loginWithTokens, isAuthenticated } = useAuth()
  const [error, setError] = useState(null)
  const [processed, setProcessed] = useState(false)
  const started = useRef(false)

  // Step 1: Read tokens from URL, store them, fetch user
  useEffect(() => {
    if (started.current) return
    started.current = true

    const handleCallback = async () => {
      const accessToken = searchParams.get('access_token')
      const refreshToken = searchParams.get('refresh_token')
      const errorParam = searchParams.get('error')

      if (errorParam) {
        setError(errorParam)
        setTimeout(() => navigate('/login', { replace: true }), 3000)
        return
      }

      if (accessToken) {
        await loginWithTokens(accessToken, refreshToken)
        setProcessed(true)
      } else {
        navigate('/login', { replace: true })
      }
    }

    handleCallback()
  }, [searchParams, loginWithTokens, navigate])

  // Step 2: Navigate ONLY after React has rendered with isAuthenticated = true
  useEffect(() => {
    if (processed && isAuthenticated) {
      navigate('/dashboard', { replace: true })
    }
  }, [processed, isAuthenticated, navigate])

  if (error) {
    return (
      <div className="loading-screen">
        <div className="text-center">
          <div className="mb-3">
            <i className="bi bi-exclamation-circle text-danger" style={{ fontSize: '3rem' }}></i>
          </div>
          <h4 className="fw-bold mb-2">Authentication Failed</h4>
          <p className="text-muted">{error}</p>
          <p className="text-muted" style={{ fontSize: '0.85rem' }}>Redirecting to login...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="loading-screen">
      <div className="text-center">
        <div className="spinner-gradient mx-auto mb-3"></div>
        <h5 className="fw-semibold mb-1">Signing you in...</h5>
        <p className="text-muted">Please wait while we set up your account</p>
      </div>
    </div>
  )
}
