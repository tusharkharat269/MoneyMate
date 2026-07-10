import { Container, Row, Col } from 'react-bootstrap'
import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer className="footer">
      <Container>
        <Row className="gy-4">
          <Col lg={4}>
            <div className="d-flex align-items-center gap-2 mb-3">
              <img src="/moneymate.svg" alt="MoneyMate" width="32" height="32" />
              <span className="text-white fw-bold fs-5 font-display">MoneyMate</span>
            </div>
            <p className="mb-0" style={{ fontSize: '0.9rem', maxWidth: '300px' }}>
              Your AI-powered financial companion. Track expenses, analyze transactions, and get smart insights to manage your money better.
            </p>
          </Col>

          <Col lg={2} md={4} xs={6}>
            <h6 className="text-white mb-3 fw-semibold">Product</h6>
            <ul className="list-unstyled" style={{ fontSize: '0.9rem' }}>
              <li className="mb-2"><Link to="/dashboard">Dashboard</Link></li>
              <li className="mb-2"><Link to="/upload">Upload</Link></li>
              <li className="mb-2"><Link to="/chat">AI Chat</Link></li>
            </ul>
          </Col>

          <Col lg={2} md={4} xs={6}>
            <h6 className="text-white mb-3 fw-semibold">Account</h6>
            <ul className="list-unstyled" style={{ fontSize: '0.9rem' }}>
              <li className="mb-2"><Link to="/login">Sign In</Link></li>
              <li className="mb-2"><Link to="/profile">Profile</Link></li>
            </ul>
          </Col>

          <Col lg={4} md={4}>
            <h6 className="text-white mb-3 fw-semibold">Stay Updated</h6>
            <p style={{ fontSize: '0.9rem' }}>
              Built with modern AI to help you take control of your finances.
            </p>
            <div className="d-flex gap-3 mt-3">
              <a href="#" className="text-muted fs-5"><i className="bi bi-github"></i></a>
              <a href="#" className="text-muted fs-5"><i className="bi bi-twitter-x"></i></a>
              <a href="#" className="text-muted fs-5"><i className="bi bi-linkedin"></i></a>
            </div>
          </Col>
        </Row>

        <hr className="my-4" style={{ borderColor: 'var(--gray-700)' }} />

        <div className="d-flex flex-wrap justify-content-between align-items-center" style={{ fontSize: '0.85rem' }}>
          <span>&copy; {new Date().getFullYear()} MoneyMate. All rights reserved.</span>
          <div className="d-flex gap-3">
            <a href="#">Privacy Policy</a>
            <a href="#">Terms of Service</a>
          </div>
        </div>
      </Container>
    </footer>
  )
}
