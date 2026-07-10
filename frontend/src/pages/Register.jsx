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

export default function Register() {
  const { isAuthenticated, loading, loginWithTokens } = useAuth()
  const location = useLocation()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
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

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    const trimmedEmail = email.trim()
    if (!trimmedEmail || !password) {
      setError('Please enter email and password.')
      return
    }
    if (password.length < 8) {
      setError('Password must be at least 8 characters.')
      return
    }
    setSubmitting(true)
    try {
      const { data } = await authAPI.register({
        email: trimmedEmail,
        password,
        name: name.trim() || undefined,
      })
      await loginWithTokens(data.access_token, data.refresh_token)
      toast.success('Account created. Welcome!')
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
              <h2 className="text-white fw-bold mb-1">Create account</h2>
              <p style={{ color: 'rgba(255,255,255,0.6)' }}>Sign up for your MoneyMate account</p>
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
                      placeholder="At least 8 characters"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      autoComplete="new-password"
                      disabled={submitting}
                      isInvalid={!!error}
                      minLength={8}
                    />
                    <Form.Text className="text-muted">Minimum 8 characters.</Form.Text>
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label>Name (optional)</Form.Label>
                    <Form.Control
                      type="text"
                      placeholder="Your name"
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      autoComplete="name"
                      disabled={submitting}
                    />
                  </Form.Group>
                  <Button
                    type="submit"
                    variant="primary"
                    className="w-100 mb-3"
                    disabled={submitting}
                  >
                    {submitting ? 'Creating account…' : 'Create account'}
                  </Button>
                </Form>

                <p className="text-center mt-4 mb-0">
                  <span className="text-muted">Already have an account? </span>
                  <Link to="/login" state={location.state} className="text-primary fw-medium text-decoration-none">
                    Sign in
                  </Link>
                </p>

                <div className="text-center mt-4">
                  <hr className="my-3" />
                  <p className="text-muted mb-0" style={{ fontSize: '0.85rem' }}>
                    By signing up, you agree to our{' '}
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
