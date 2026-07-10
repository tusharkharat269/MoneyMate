import { useState } from 'react'
import { Container, Row, Col, Card, Form, Modal } from 'react-bootstrap'
import toast, { Toaster } from 'react-hot-toast'
import { useAuth } from '../context/AuthContext'
import { userAPI } from '../services/api'
import { useNavigate } from 'react-router-dom'

export default function Profile() {
  const { user, refreshUser, logout, logoutAll } = useAuth()
  const navigate = useNavigate()
  const [editing, setEditing] = useState(false)
  const [name, setName] = useState(user?.name || '')
  const [saving, setSaving] = useState(false)
  const [showDeleteModal, setShowDeleteModal] = useState(false)
  const [showLogoutModal, setShowLogoutModal] = useState(false)

  const handleSave = async () => {
    if (!name.trim()) {
      toast.error('Name cannot be empty')
      return
    }

    setSaving(true)
    try {
      await userAPI.updateMe({ name: name.trim() })
      await refreshUser()
      setEditing(false)
      toast.success('Profile updated successfully')
    } catch {
      toast.error('Failed to update profile')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async () => {
    try {
      await userAPI.deleteMe()
      await logout()
      navigate('/')
      toast.success('Account deactivated')
    } catch {
      toast.error('Failed to deactivate account')
    }
    setShowDeleteModal(false)
  }

  const handleLogoutAll = async () => {
    try {
      await logoutAll()
      navigate('/login')
      toast.success('Logged out from all devices')
    } catch {
      toast.error('Failed to logout from all devices')
    }
    setShowLogoutModal(false)
  }

  const formatDate = (dateStr) => {
    if (!dateStr) return 'N/A'
    return new Date(dateStr).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  return (
    <>
      <Toaster position="top-right" />

      <div className="page-header">
        <Container>
          <h2 className="fw-bold mb-1">
            <i className="bi bi-person me-2"></i> Profile
          </h2>
          <p className="mb-0 opacity-75">Manage your account settings</p>
        </Container>
      </div>

      <Container className="pb-5">
        <Row className="justify-content-center">
          <Col lg={8}>
            {/* Profile Card */}
            <Card className="border-0 shadow-sm overflow-hidden mb-4" style={{ borderRadius: 'var(--radius-xl)' }}>
              <div className="profile-header">
                {user?.picture ? (
                  <img
                    src={user.picture}
                    alt={user.name}
                    className="profile-avatar mb-3"
                    referrerPolicy="no-referrer"
                  />
                ) : (
                  <div
                    className="rounded-circle mx-auto mb-3 d-flex align-items-center justify-content-center"
                    style={{
                      width: 120,
                      height: 120,
                      background: 'rgba(255,255,255,0.2)',
                      color: 'white',
                      fontSize: '3rem',
                      fontWeight: 700,
                      border: '4px solid rgba(255,255,255,0.3)',
                    }}
                  >
                    {user?.name?.charAt(0)?.toUpperCase() || 'U'}
                  </div>
                )}
                <h3 className="fw-bold mb-1">{user?.name || 'User'}</h3>
                <p className="mb-0 opacity-75">{user?.email}</p>
              </div>

              <Card.Body className="p-4" style={{ marginTop: '-1rem' }}>
                {/* Account Info */}
                <div className="p-4 bg-white rounded-3 shadow-sm" style={{ marginTop: '-2rem', position: 'relative', zIndex: 1 }}>
                  <div className="d-flex justify-content-between align-items-center mb-3">
                    <h5 className="fw-bold mb-0">Account Information</h5>
                    {!editing && (
                      <button className="btn btn-outline-gradient btn-sm" onClick={() => setEditing(true)}>
                        <i className="bi bi-pencil me-1"></i> Edit
                      </button>
                    )}
                  </div>

                  {editing ? (
                    <Form onSubmit={(e) => { e.preventDefault(); handleSave() }}>
                      <Form.Group className="mb-3">
                        <Form.Label className="fw-medium text-muted" style={{ fontSize: '0.85rem' }}>Full Name</Form.Label>
                        <Form.Control
                          type="text"
                          value={name}
                          onChange={(e) => setName(e.target.value)}
                          style={{ borderRadius: 'var(--radius)', padding: '0.65rem 1rem' }}
                        />
                      </Form.Group>

                      <Form.Group className="mb-4">
                        <Form.Label className="fw-medium text-muted" style={{ fontSize: '0.85rem' }}>Email</Form.Label>
                        <Form.Control
                          type="email"
                          value={user?.email || ''}
                          disabled
                          style={{ borderRadius: 'var(--radius)', padding: '0.65rem 1rem', background: 'var(--gray-50)' }}
                        />
                        <Form.Text className="text-muted">Email is managed by Google and cannot be changed.</Form.Text>
                      </Form.Group>

                      <div className="d-flex gap-2">
                        <button className="btn btn-gradient" type="submit" disabled={saving}>
                          {saving ? (
                            <>
                              <span className="spinner-border spinner-border-sm me-2"></span> Saving...
                            </>
                          ) : (
                            <>
                              <i className="bi bi-check-lg me-1"></i> Save Changes
                            </>
                          )}
                        </button>
                        <button className="btn btn-outline-secondary" type="button" onClick={() => { setEditing(false); setName(user?.name || '') }} style={{ borderRadius: 'var(--radius)' }}>
                          Cancel
                        </button>
                      </div>
                    </Form>
                  ) : (
                    <div>
                      <Row className="g-4">
                        {[
                          { label: 'Full Name', value: user?.name || 'Not set', icon: 'bi-person' },
                          { label: 'Email', value: user?.email || 'N/A', icon: 'bi-envelope' },
                          { label: 'Provider', value: user?.provider ? user.provider.charAt(0).toUpperCase() + user.provider.slice(1) : 'N/A', icon: 'bi-google' },
                          { label: 'Status', value: user?.is_active ? 'Active' : 'Inactive', icon: 'bi-circle-fill', valueColor: user?.is_active ? 'var(--success)' : 'var(--danger)' },
                          { label: 'Member Since', value: formatDate(user?.created_at), icon: 'bi-calendar' },
                          { label: 'Last Login', value: formatDate(user?.last_login), icon: 'bi-clock-history' },
                        ].map((item, i) => (
                          <Col md={6} key={i}>
                            <div className="d-flex align-items-center gap-3 p-3 rounded-3" style={{ background: 'var(--gray-50)' }}>
                              <div
                                className="icon-circle flex-shrink-0"
                                style={{ background: 'rgba(79,70,229,0.1)', color: 'var(--primary)' }}
                              >
                                <i className={`bi ${item.icon}`} style={{ fontSize: '0.85rem' }}></i>
                              </div>
                              <div>
                                <div className="text-muted" style={{ fontSize: '0.75rem' }}>{item.label}</div>
                                <div className="fw-medium" style={{ fontSize: '0.9rem', color: item.valueColor || 'inherit' }}>
                                  {item.value}
                                </div>
                              </div>
                            </div>
                          </Col>
                        ))}
                      </Row>
                    </div>
                  )}
                </div>
              </Card.Body>
            </Card>

            {/* Security Section */}
            <Card className="border-0 shadow-sm mb-4" style={{ borderRadius: 'var(--radius-lg)' }}>
              <Card.Body className="p-4">
                <h5 className="fw-bold mb-3">
                  <i className="bi bi-shield-lock me-2 text-primary"></i> Security
                </h5>

                <div className="d-flex flex-column gap-3">
                  <div className="d-flex justify-content-between align-items-center p-3 rounded-3" style={{ background: 'var(--gray-50)' }}>
                    <div>
                      <div className="fw-medium">Logout from all devices</div>
                      <div className="text-muted" style={{ fontSize: '0.85rem' }}>Revoke all active sessions</div>
                    </div>
                    <button className="btn btn-outline-secondary btn-sm" onClick={() => setShowLogoutModal(true)} style={{ borderRadius: 'var(--radius)' }}>
                      <i className="bi bi-box-arrow-right me-1"></i> Logout All
                    </button>
                  </div>
                </div>
              </Card.Body>
            </Card>

            {/* Danger Zone */}
            <Card className="border-0 shadow-sm" style={{ borderRadius: 'var(--radius-lg)', borderLeft: '4px solid var(--danger)' }}>
              <Card.Body className="p-4">
                <h5 className="fw-bold mb-1 text-danger">
                  <i className="bi bi-exclamation-triangle me-2"></i> Danger Zone
                </h5>
                <p className="text-muted mb-3" style={{ fontSize: '0.9rem' }}>
                  Permanently deactivate your account and remove your data.
                </p>
                <button className="btn btn-outline-danger btn-sm" onClick={() => setShowDeleteModal(true)} style={{ borderRadius: 'var(--radius)' }}>
                  <i className="bi bi-trash me-1"></i> Deactivate Account
                </button>
              </Card.Body>
            </Card>
          </Col>
        </Row>
      </Container>

      {/* Delete Confirmation Modal */}
      <Modal show={showDeleteModal} onHide={() => setShowDeleteModal(false)} centered>
        <Modal.Body className="p-4 text-center">
          <div
            className="d-inline-flex align-items-center justify-content-center rounded-circle mb-3"
            style={{ width: 64, height: 64, background: 'rgba(239,68,68,0.1)', color: 'var(--danger)', fontSize: '1.5rem' }}
          >
            <i className="bi bi-exclamation-triangle"></i>
          </div>
          <h5 className="fw-bold mb-2">Deactivate Account?</h5>
          <p className="text-muted mb-4">
            This will deactivate your account. Your data will be preserved but you won't be able to access it until reactivation.
          </p>
          <div className="d-flex gap-2 justify-content-center">
            <button className="btn btn-outline-secondary px-4" onClick={() => setShowDeleteModal(false)} style={{ borderRadius: 'var(--radius)' }}>
              Cancel
            </button>
            <button className="btn btn-danger px-4" onClick={handleDelete} style={{ borderRadius: 'var(--radius)' }}>
              Deactivate
            </button>
          </div>
        </Modal.Body>
      </Modal>

      {/* Logout All Modal */}
      <Modal show={showLogoutModal} onHide={() => setShowLogoutModal(false)} centered>
        <Modal.Body className="p-4 text-center">
          <div
            className="d-inline-flex align-items-center justify-content-center rounded-circle mb-3"
            style={{ width: 64, height: 64, background: 'rgba(245,158,11,0.1)', color: 'var(--warning)', fontSize: '1.5rem' }}
          >
            <i className="bi bi-box-arrow-right"></i>
          </div>
          <h5 className="fw-bold mb-2">Logout from all devices?</h5>
          <p className="text-muted mb-4">
            This will revoke all your active sessions. You will need to sign in again on all devices.
          </p>
          <div className="d-flex gap-2 justify-content-center">
            <button className="btn btn-outline-secondary px-4" onClick={() => setShowLogoutModal(false)} style={{ borderRadius: 'var(--radius)' }}>
              Cancel
            </button>
            <button className="btn btn-warning px-4 text-white" onClick={handleLogoutAll} style={{ borderRadius: 'var(--radius)' }}>
              Logout All
            </button>
          </div>
        </Modal.Body>
      </Modal>
    </>
  )
}
