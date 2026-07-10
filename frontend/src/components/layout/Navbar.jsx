import { useState, useEffect } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { Navbar as BsNavbar, Nav, Container, Dropdown } from 'react-bootstrap'
import { useAuth } from '../../context/AuthContext'

export default function Navbar() {
  const { user, isAuthenticated, logout } = useAuth()
  const navigate = useNavigate()
  const [scrolled, setScrolled] = useState(false)
  const [expanded, setExpanded] = useState(false)

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  const handleLogout = async () => {
    await logout()
    navigate('/')
  }

  return (
    <BsNavbar
      expand="lg"
      fixed="top"
      className={`navbar-custom py-2 ${scrolled ? 'scrolled' : ''}`}
      expanded={expanded}
      onToggle={setExpanded}
    >
      <Container>
        <BsNavbar.Brand as={Link} to="/" className="navbar-brand-custom d-flex align-items-center gap-2">
          <img src="/moneymate.svg" alt="MoneyMate" width="36" height="36" />
          <span>MoneyMate</span>
        </BsNavbar.Brand>

        <BsNavbar.Toggle aria-controls="main-nav" className="border-0 shadow-none" />

        <BsNavbar.Collapse id="main-nav">
          <Nav className="ms-auto align-items-center gap-1">
            {isAuthenticated ? (
              <>
                <Nav.Link
                  as={NavLink}
                  to="/dashboard"
                  onClick={() => setExpanded(false)}
                >
                  <i className="bi bi-grid-1x2 me-1"></i> Dashboard
                </Nav.Link>
                <Nav.Link
                  as={NavLink}
                  to="/upload"
                  onClick={() => setExpanded(false)}
                >
                  <i className="bi bi-cloud-upload me-1"></i> Upload
                </Nav.Link>
                <Nav.Link
                  as={NavLink}
                  to="/chat"
                  onClick={() => setExpanded(false)}
                >
                  <i className="bi bi-chat-dots me-1"></i> AI Chat
                </Nav.Link>

                <Dropdown align="end" className="ms-2">
                  <Dropdown.Toggle
                    variant="link"
                    className="d-flex align-items-center gap-2 text-decoration-none p-1 border-0"
                    style={{ boxShadow: 'none' }}
                  >
                    {user?.picture ? (
                      <img
                        src={user.picture}
                        alt={user.name || 'User'}
                        width="34"
                        height="34"
                        className="rounded-circle"
                        style={{ objectFit: 'cover' }}
                        referrerPolicy="no-referrer"
                      />
                    ) : (
                      <div
                        className="rounded-circle d-flex align-items-center justify-content-center"
                        style={{
                          width: 34,
                          height: 34,
                          background: 'var(--gradient-primary)',
                          color: 'white',
                          fontWeight: 600,
                          fontSize: '0.85rem',
                        }}
                      >
                        {user?.name?.charAt(0)?.toUpperCase() || 'U'}
                      </div>
                    )}
                    <span className="d-none d-lg-inline text-dark fw-medium" style={{ fontSize: '0.9rem' }}>
                      {user?.name?.split(' ')[0] || 'User'}
                    </span>
                  </Dropdown.Toggle>

                  <Dropdown.Menu className="shadow border-0 mt-2" style={{ borderRadius: 'var(--radius)' }}>
                    <div className="px-3 py-2 border-bottom">
                      <div className="fw-semibold" style={{ fontSize: '0.9rem' }}>{user?.name || 'User'}</div>
                      <div className="text-muted" style={{ fontSize: '0.8rem' }}>{user?.email}</div>
                    </div>
                    <Dropdown.Item as={Link} to="/profile" className="py-2">
                      <i className="bi bi-person me-2"></i> Profile
                    </Dropdown.Item>
                    <Dropdown.Item as={Link} to="/dashboard" className="py-2">
                      <i className="bi bi-grid-1x2 me-2"></i> Dashboard
                    </Dropdown.Item>
                    <Dropdown.Divider />
                    <Dropdown.Item onClick={handleLogout} className="py-2 text-danger">
                      <i className="bi bi-box-arrow-right me-2"></i> Logout
                    </Dropdown.Item>
                  </Dropdown.Menu>
                </Dropdown>
              </>
            ) : (
              <>
                <Nav.Link as={NavLink} to="/" onClick={() => setExpanded(false)}>
                  Home
                </Nav.Link>
                <Nav.Link as={NavLink} to="/login" className="ms-2" onClick={() => setExpanded(false)}>
                  <span className="btn btn-gradient btn-sm px-3 py-1">
                    <i className="bi bi-box-arrow-in-right me-1"></i> Sign In
                  </span>
                </Nav.Link>
              </>
            )}
          </Nav>
        </BsNavbar.Collapse>
      </Container>
    </BsNavbar>
  )
}
