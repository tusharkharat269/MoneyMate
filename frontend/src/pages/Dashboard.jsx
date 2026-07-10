import { useState, useEffect } from 'react'
import { Container, Row, Col, Card, Spinner } from 'react-bootstrap'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { dashboardAPI } from '../services/api'

const quickActions = [
  {
    icon: 'bi-cloud-upload',
    title: 'Upload Statement',
    desc: 'Import your bank statement',
    link: '/upload',
    color: '#4f46e5',
    bg: 'rgba(79,70,229,0.1)',
  },
  {
    icon: 'bi-chat-dots',
    title: 'AI Chat',
    desc: 'Ask about your finances',
    link: '/chat',
    color: '#06b6d4',
    bg: 'rgba(6,182,212,0.1)',
  },
  {
    icon: 'bi-person',
    title: 'Profile',
    desc: 'Manage your account',
    link: '/profile',
    color: '#10b981',
    bg: 'rgba(16,185,129,0.1)',
  },
]

const recentActivity = [
  { icon: 'bi-file-earmark-pdf', text: 'Bank statement uploaded', time: 'Just now', color: '#4f46e5' },
  { icon: 'bi-chat-dots', text: 'AI analysis completed', time: '2 min ago', color: '#06b6d4' },
  { icon: 'bi-check-circle', text: 'Transactions categorized', time: '5 min ago', color: '#10b981' },
]

export default function Dashboard() {
  const { user } = useAuth()
  const [greeting] = useState(() => {
    const hour = new Date().getHours()
    if (hour < 12) return 'Good Morning'
    if (hour < 17) return 'Good Afternoon'
    return 'Good Evening'
  })

  const [dashboardData, setDashboardData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let cancelled = false
    async function fetchDashboard() {
      try {
        setError(null)
        const { data } = await dashboardAPI.getDashboard()
        if (!cancelled) setDashboardData(data)
      } catch (err) {
        if (!cancelled) setError(err.response?.data?.detail || 'Failed to load dashboard')
      } finally {
        if (!cancelled) setLoading(false)
      }
    }
    fetchDashboard()
    return () => { cancelled = true }
  }, [])

  return (
    <>
      {/* Header */}
      <div className="page-header">
        <Container>
          <Row className="align-items-center">
            <Col>
              <h2 className="fw-bold mb-1">
                {greeting}, {user?.name?.split(' ')[0] || 'there'}! <span style={{ fontSize: '1.5rem' }}>&#128075;</span>
              </h2>
              <p className="mb-0 opacity-75">Here's your financial overview</p>
            </Col>
          </Row>
        </Container>
      </div>

      <Container className="pb-5">
        {loading && (
          <div className="text-center py-5">
            <Spinner animation="border" variant="primary" />
            <p className="mt-2 text-muted">Loading your dashboard...</p>
          </div>
        )}
        {error && (
          <div className="alert alert-warning mb-4" role="alert">
            {error}
          </div>
        )}
        {!loading && (
        <>
        {/* Stat Cards */}
        <Row className="g-3 mb-4">
          {[
            { label: 'Total Uploaded', value: dashboardData?.stats?.total_uploads ?? '--', icon: 'bi-file-earmark-text', color: '#4f46e5', bg: 'rgba(79,70,229,0.1)', sub: 'Statements' },
            { label: 'Transactions', value: dashboardData?.stats?.total_transactions ?? '--', icon: 'bi-receipt', color: '#06b6d4', bg: 'rgba(6,182,212,0.1)', sub: 'Total processed' },
            { label: 'AI Chats', value: dashboardData?.stats?.total_chat_sessions ?? '--', icon: 'bi-chat-square-text', color: '#10b981', bg: 'rgba(16,185,129,0.1)', sub: 'Conversations' },
            { label: 'Account Status', value: dashboardData?.stats?.account_status ?? 'Active', icon: 'bi-shield-check', color: '#f59e0b', bg: 'rgba(245,158,11,0.1)', sub: dashboardData?.stats?.is_verified ? 'Verified' : 'Pending' },
          ].map((stat, i) => (
            <Col xs={6} lg={3} key={i}>
              <div className="stat-card">
                <div className="d-flex align-items-start justify-content-between mb-3">
                  <div className="stat-icon" style={{ background: stat.bg, color: stat.color }}>
                    <i className={`bi ${stat.icon}`}></i>
                  </div>
                  <i className="bi bi-three-dots text-muted"></i>
                </div>
                <h3 className="fw-bold mb-0" style={{ fontSize: '1.5rem' }}>{stat.value}</h3>
                <div className="d-flex justify-content-between align-items-center mt-1">
                  <span className="text-muted" style={{ fontSize: '0.85rem' }}>{stat.label}</span>
                  <span className="badge" style={{ background: stat.bg, color: stat.color, fontSize: '0.7rem' }}>
                    {stat.sub}
                  </span>
                </div>
              </div>
            </Col>
          ))}
        </Row>

        <Row className="g-4">
          {/* Quick Actions */}
          <Col lg={8}>
            <Card className="border-0 shadow-sm" style={{ borderRadius: 'var(--radius-lg)' }}>
              <Card.Body className="p-4">
                <div className="d-flex justify-content-between align-items-center mb-4">
                  <h5 className="fw-bold mb-0">Quick Actions</h5>
                  <span className="text-muted" style={{ fontSize: '0.85rem' }}>Get started</span>
                </div>

                <Row className="g-3">
                  {quickActions.map((action, i) => (
                    <Col md={4} key={i}>
                      <Link to={action.link} className="text-decoration-none">
                        <div
                          className="p-4 rounded-3 text-center h-100"
                          style={{
                            border: '2px dashed var(--gray-200)',
                            transition: 'var(--transition)',
                            cursor: 'pointer',
                          }}
                          onMouseEnter={(e) => {
                            e.currentTarget.style.borderColor = action.color
                            e.currentTarget.style.background = action.bg
                          }}
                          onMouseLeave={(e) => {
                            e.currentTarget.style.borderColor = 'var(--gray-200)'
                            e.currentTarget.style.background = 'transparent'
                          }}
                        >
                          <div
                            className="d-inline-flex align-items-center justify-content-center rounded-circle mb-3"
                            style={{ width: 56, height: 56, background: action.bg, color: action.color, fontSize: '1.35rem' }}
                          >
                            <i className={`bi ${action.icon}`}></i>
                          </div>
                          <h6 className="fw-bold text-dark mb-1">{action.title}</h6>
                          <p className="text-muted mb-0" style={{ fontSize: '0.8rem' }}>{action.desc}</p>
                        </div>
                      </Link>
                    </Col>
                  ))}
                </Row>

                {/* Getting Started Guide */}
                <div
                  className="mt-4 p-4 rounded-3"
                  style={{ background: 'var(--gradient-primary)' }}
                >
                  <Row className="align-items-center">
                    <Col>
                      <h6 className="text-white fw-bold mb-1">
                        <i className="bi bi-lightning-charge me-2"></i>
                        Get Started with MoneyMate
                      </h6>
                      <p className="mb-0" style={{ color: 'rgba(255,255,255,0.8)', fontSize: '0.85rem' }}>
                        Upload your first bank statement to unlock AI-powered financial insights.
                      </p>
                    </Col>
                    <Col xs="auto">
                      <Link to="/upload" className="btn btn-light btn-sm px-3 fw-semibold" style={{ borderRadius: 'var(--radius)' }}>
                        Upload Now <i className="bi bi-arrow-right ms-1"></i>
                      </Link>
                    </Col>
                  </Row>
                </div>
              </Card.Body>
            </Card>
          </Col>

          {/* Recent Activity */}
          <Col lg={4}>
            <Card className="border-0 shadow-sm h-100" style={{ borderRadius: 'var(--radius-lg)' }}>
              <Card.Body className="p-4">
                <div className="d-flex justify-content-between align-items-center mb-4">
                  <h5 className="fw-bold mb-0">Recent Activity</h5>
                  <span className="badge bg-primary bg-opacity-10 text-primary" style={{ borderRadius: 'var(--radius)' }}>
                    Today
                  </span>
                </div>

                <div className="d-flex flex-column gap-3">
                  {recentActivity.map((item, i) => (
                    <div key={i} className="d-flex align-items-center gap-3">
                      <div
                        className="icon-circle flex-shrink-0"
                        style={{ background: `${item.color}15`, color: item.color }}
                      >
                        <i className={`bi ${item.icon}`} style={{ fontSize: '0.9rem' }}></i>
                      </div>
                      <div className="flex-grow-1">
                        <div className="fw-medium" style={{ fontSize: '0.9rem' }}>{item.text}</div>
                        <div className="text-muted" style={{ fontSize: '0.75rem' }}>{item.time}</div>
                      </div>
                    </div>
                  ))}
                </div>

                <hr className="my-3" />

                {/* Account Info */}
                <div className="p-3 rounded-3" style={{ background: 'var(--gray-50)' }}>
                  <div className="d-flex align-items-center gap-3">
                    {user?.picture ? (
                      <img
                        src={user.picture}
                        alt={user.name}
                        width="44"
                        height="44"
                        className="rounded-circle"
                        style={{ objectFit: 'cover' }}
                        referrerPolicy="no-referrer"
                      />
                    ) : (
                      <div
                        className="rounded-circle d-flex align-items-center justify-content-center"
                        style={{ width: 44, height: 44, background: 'var(--gradient-primary)', color: 'white', fontWeight: 700 }}
                      >
                        {user?.name?.charAt(0) || 'U'}
                      </div>
                    )}
                    <div>
                      <div className="fw-semibold" style={{ fontSize: '0.9rem' }}>{user?.name || 'User'}</div>
                      <div className="text-muted" style={{ fontSize: '0.8rem' }}>{user?.email}</div>
                    </div>
                  </div>
                </div>
              </Card.Body>
            </Card>
          </Col>
        </Row>
        </>
        )}
      </Container>
    </>
  )
}
