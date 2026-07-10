import { useState } from 'react'
import { Container, Row, Col, Card, Form, Button } from 'react-bootstrap'
import { Link, Navigate, useLocation } from 'react-router-dom'
import toast from 'react-hot-toast'
import { useAuth } from '../context/AuthContext'
import { authAPI } from '../services/api'

function getErrorMessage(err) {
  const detail = err.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg
  return 'Something went wrong. Please try again.'
}

export default function Login() {
  const { isAuthenticated, loading, loginWithTokens } = useAuth()
  const location = useLocation()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const from = location.state?.from?.pathname || '/dashboard'

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="spinner-gradient"></div>
      </div>
    )
  }

  if (isAuthenticated) {
    return <Navigate to={from} replace />
  }

  const handleGoogleLogin = () => {
    window.location.href = authAPI.googleLogin()
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (!email.trim() || !password) {
      setError('Please enter email and password.')
      return
    }
    setSubmitting(true)
    try {
      const { data } = await authAPI.login({ email: email.trim(), password })
      await loginWithTokens(data.access_token, data.refresh_token)
      toast.success('Signed in successfully.')
      window.location.href = from
    } catch (err) {
      const msg = getErrorMessage(err)
      setError(msg)
      toast.error(msg)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div
      className="min-vh-100 d-flex align-items-center"
      style={{
        background: 'var(--gradient-hero)',
        marginTop: '-72px',
        paddingTop: '72px',
      }}
    >
      <Container>
        <Row className="justify-content-center">
          <Col md={8} lg={5} xl={4}>
            <div className="text-center mb-4">
              <img src="/moneymate.svg" alt="MoneyMate" width="56" height="56" className="mb-3" />
              <h2 className="text-white fw-bold mb-1">Welcome Back</h2>
              <p style={{ color: 'rgba(255,255,255,0.6)' }}>Sign in to your MoneyMate account</p>
            </div>

            <Card
              className="border-0 shadow-lg"
              style={{ borderRadius: 'var(--radius-xl)', overflow: 'hidden' }}
            >
              <Card.Body className="p-4 p-md-5">
                <Form onSubmit={handleSubmit} noValidate>
                  {error && (
                    <div className="alert alert-danger py-2 mb-3" role="alert">
                      {error}
                    </div>
                  )}
                  <Form.Group className="mb-3">
                    <Form.Label>Email</Form.Label>
                    <Form.Control
                      type="email"
                      placeholder="you@example.com"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      autoComplete="email"
                      disabled={submitting}
                      isInvalid={!!error}
                    />
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label>Password</Form.Label>
                    <Form.Control
                      type="password"
                      placeholder="••••••••"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      autoComplete="current-password"
                      disabled={submitting}
                      isInvalid={!!error}
                    />
                  </Form.Group>
                  <Button
                    type="submit"
                    variant="primary"
                    className="w-100 mb-3"
                    disabled={submitting}
                  >
                    {submitting ? 'Signing in…' : 'Sign in'}
                  </Button>
                </Form>

                <div className="text-center mb-3">
                  <span className="text-muted">or</span>
                </div>
                <button
                  type="button"
                  className="btn btn-google w-100 justify-content-center"
                  onClick={handleGoogleLogin}
                >
                  <svg width="20" height="20" viewBox="0 0 24 24">
                    <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.1z"/>
                    <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                    <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
                    <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
                  </svg>
                  Continue with Google
                </button>

                <p className="text-center mt-4 mb-0">
                  <span className="text-muted">Don&apos;t have an account? </span>
                  <Link to="/register" state={location.state} className="text-primary fw-medium text-decoration-none">
                    Sign up
                  </Link>
                </p>

                <div className="text-center mt-4">
                  <hr className="my-3" />
                  <p className="text-muted mb-0" style={{ fontSize: '0.85rem' }}>
                    By signing in, you agree to our{' '}
                    <a href="#" className="text-primary text-decoration-none">Terms</a>{' '}
                    and{' '}
                    <a href="#" className="text-primary text-decoration-none">Privacy Policy</a>
                  </p>
                </div>
              </Card.Body>
            </Card>

            <div className="text-center mt-4">
              <p style={{ color: 'rgba(255,255,255,0.5)', fontSize: '0.85rem' }}>
                <i className="bi bi-shield-lock me-1"></i>
                Your data is encrypted and secure
              </p>
            </div>
          </Col>
        </Row>
      </Container>
    </div>
  )
}
