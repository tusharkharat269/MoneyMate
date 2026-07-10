import { Link } from 'react-router-dom'
import { Container } from 'react-bootstrap'

export default function NotFound() {
  return (
    <div
      className="min-vh-100 d-flex align-items-center"
      style={{ marginTop: '-72px', paddingTop: '72px' }}
    >
      <Container className="text-center py-5">
        <div className="mb-4">
          <span
            className="d-inline-block font-display fw-bold gradient-text"
            style={{ fontSize: '8rem', lineHeight: 1 }}
          >
            404
          </span>
        </div>
        <h2 className="fw-bold mb-3">Page Not Found</h2>
        <p className="text-muted mb-4 mx-auto" style={{ maxWidth: 400 }}>
          The page you're looking for doesn't exist or has been moved.
        </p>
        <div className="d-flex gap-3 justify-content-center">
          <Link to="/" className="btn btn-gradient px-4">
            <i className="bi bi-house me-2"></i> Go Home
          </Link>
          <Link to="/dashboard" className="btn btn-outline-gradient px-4">
            <i className="bi bi-grid-1x2 me-2"></i> Dashboard
          </Link>
        </div>
      </Container>
    </div>
  )
}
