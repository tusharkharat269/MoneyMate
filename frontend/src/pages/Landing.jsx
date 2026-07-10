import { Link } from 'react-router-dom'
import { Container, Row, Col, Card } from 'react-bootstrap'

const features = [
  {
    icon: 'bi-file-earmark-pdf',
    color: 'feature-icon-primary',
    title: 'Smart PDF Upload',
    desc: 'Upload your bank statements in PDF format and let our AI extract and categorize every transaction automatically.',
  },
  {
    icon: 'bi-robot',
    color: 'feature-icon-accent',
    title: 'AI Chat Assistant',
    desc: 'Ask questions about your spending in natural language. Get instant insights, summaries, and financial advice.',
  },
  {
    icon: 'bi-graph-up-arrow',
    color: 'feature-icon-success',
    title: 'Expense Analytics',
    desc: 'Visualize your spending patterns with beautiful charts. Understand where your money goes each month.',
  },
  {
    icon: 'bi-shield-lock',
    color: 'feature-icon-warning',
    title: 'Bank-Grade Security',
    desc: 'Your data is encrypted and protected with enterprise-grade security. We never share your financial data.',
  },
]

const stats = [
  { value: '10K+', label: 'Transactions Analyzed' },
  { value: '99.9%', label: 'Uptime Guaranteed' },
  { value: 'AI', label: 'Powered Insights' },
  { value: '256-bit', label: 'Encryption' },
]

export default function Landing() {
  return (
    <>
      {/* Hero Section */}
      <section className="hero-section" style={{ marginTop: '-72px' }}>
        <Container className="position-relative" style={{ zIndex: 1 }}>
          <Row className="align-items-center min-vh-100 py-5">
            <Col lg={6} className="text-white">
              <div className="animate-fade-up">
                <span className="badge bg-white bg-opacity-10 text-white px-3 py-2 mb-4 fw-normal" style={{ borderRadius: 'var(--radius)', fontSize: '0.85rem' }}>
                  <i className="bi bi-stars me-1"></i> AI-Powered Finance Tracker
                </span>
              </div>

              <h1 className="display-3 fw-bold mb-4 animate-fade-up" style={{ lineHeight: 1.1 }}>
                Take Control of Your{' '}
                <span style={{ background: 'linear-gradient(135deg, #67e8f9, #a78bfa)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
                  Finances
                </span>
              </h1>

              <p className="fs-5 mb-4 animate-fade-up-delay" style={{ color: 'rgba(255,255,255,0.7)', maxWidth: '500px' }}>
                Upload bank statements, chat with AI about your spending, and get actionable insights to save more and spend smarter.
              </p>

              <div className="d-flex flex-wrap gap-3 animate-fade-up-delay-2">
                <Link to="/login" className="btn btn-gradient btn-lg px-4">
                  Get Started Free <i className="bi bi-arrow-right ms-2"></i>
                </Link>
                <a href="#features" className="btn btn-outline-light btn-lg px-4" style={{ borderRadius: 'var(--radius)' }}>
                  Learn More
                </a>
              </div>

              {/* Stats Strip */}
              <div className="d-flex flex-wrap gap-4 mt-5 pt-3 animate-fade-up-delay-2">
                {stats.map((stat, i) => (
                  <div key={i}>
                    <div className="fw-bold fs-4" style={{ color: 'var(--accent-light)' }}>{stat.value}</div>
                    <div style={{ fontSize: '0.8rem', color: 'rgba(255,255,255,0.5)' }}>{stat.label}</div>
                  </div>
                ))}
              </div>
            </Col>

            <Col lg={6} className="d-none d-lg-block">
              <div className="animate-fade-right">
                <div className="glass-card p-4" style={{ background: 'rgba(255,255,255,0.08)', borderColor: 'rgba(255,255,255,0.15)' }}>
                  {/* Mock Dashboard Preview */}
                  <div className="d-flex gap-2 mb-4">
                    <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#ef4444' }}></div>
                    <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#f59e0b' }}></div>
                    <div style={{ width: 12, height: 12, borderRadius: '50%', background: '#10b981' }}></div>
                  </div>

                  <Row className="g-3 mb-3">
                    <Col xs={4}>
                      <div className="p-3 rounded-3" style={{ background: 'rgba(79,70,229,0.2)' }}>
                        <div style={{ fontSize: '0.7rem', color: 'rgba(255,255,255,0.6)' }}>Total Spent</div>
                        <div className="text-white fw-bold">$12,450</div>
                      </div>
                    </Col>
                    <Col xs={4}>
                      <div className="p-3 rounded-3" style={{ background: 'rgba(16,185,129,0.2)' }}>
                        <div style={{ fontSize: '0.7rem', color: 'rgba(255,255,255,0.6)' }}>Savings</div>
                        <div className="text-white fw-bold">$3,200</div>
                      </div>
                    </Col>
                    <Col xs={4}>
                      <div className="p-3 rounded-3" style={{ background: 'rgba(6,182,212,0.2)' }}>
                        <div style={{ fontSize: '0.7rem', color: 'rgba(255,255,255,0.6)' }}>Transactions</div>
                        <div className="text-white fw-bold">248</div>
                      </div>
                    </Col>
                  </Row>

                  {/* Chart Bars */}
                  <div className="d-flex align-items-end gap-2 justify-content-center" style={{ height: 120 }}>
                    {[60, 80, 45, 90, 70, 55, 85, 40, 75, 65, 95, 50].map((h, i) => (
                      <div
                        key={i}
                        style={{
                          width: '7%',
                          height: `${h}%`,
                          borderRadius: '4px 4px 0 0',
                          background: i === 9 ? 'var(--accent-light)' : 'rgba(79,70,229,0.4)',
                          transition: 'all 0.5s ease',
                        }}
                      ></div>
                    ))}
                  </div>
                  <div className="d-flex justify-content-between mt-2" style={{ fontSize: '0.65rem', color: 'rgba(255,255,255,0.4)' }}>
                    <span>Jan</span><span>Feb</span><span>Mar</span><span>Apr</span><span>May</span><span>Jun</span>
                    <span>Jul</span><span>Aug</span><span>Sep</span><span>Oct</span><span>Nov</span><span>Dec</span>
                  </div>
                </div>
              </div>
            </Col>
          </Row>
        </Container>
      </section>

      {/* Features Section */}
      <section id="features" className="section-padding">
        <Container>
          <div className="text-center mb-5">
            <span className="badge bg-primary bg-opacity-10 text-primary px-3 py-2 mb-3" style={{ borderRadius: 'var(--radius)' }}>
              Features
            </span>
            <h2 className="display-5 fw-bold mb-3">
              Everything You Need to{' '}
              <span className="gradient-text">Manage Money</span>
            </h2>
            <p className="text-muted fs-5 mx-auto" style={{ maxWidth: '600px' }}>
              Powerful tools designed to help you understand and optimize your financial life.
            </p>
          </div>

          <Row className="g-4">
            {features.map((feature, i) => (
              <Col md={6} lg={3} key={i}>
                <Card className="card-hover h-100 border-0 p-4 bg-white">
                  <Card.Body className="p-0">
                    <div className={`feature-icon ${feature.color}`}>
                      <i className={`bi ${feature.icon}`}></i>
                    </div>
                    <h5 className="fw-bold mb-2">{feature.title}</h5>
                    <p className="text-muted mb-0" style={{ fontSize: '0.9rem' }}>
                      {feature.desc}
                    </p>
                  </Card.Body>
                </Card>
              </Col>
            ))}
          </Row>
        </Container>
      </section>

      {/* How It Works */}
      <section className="section-padding" style={{ background: 'var(--gray-100)' }}>
        <Container>
          <div className="text-center mb-5">
            <span className="badge bg-primary bg-opacity-10 text-primary px-3 py-2 mb-3" style={{ borderRadius: 'var(--radius)' }}>
              How It Works
            </span>
            <h2 className="display-5 fw-bold mb-3">
              Three Simple <span className="gradient-text">Steps</span>
            </h2>
          </div>

          <Row className="g-4 justify-content-center">
            {[
              { step: '01', icon: 'bi-cloud-arrow-up', title: 'Upload Statement', desc: 'Upload your bank statement PDF. We support all major banks and formats.' },
              { step: '02', icon: 'bi-cpu', title: 'AI Processes Data', desc: 'Our AI extracts, categorizes, and analyzes every transaction automatically.' },
              { step: '03', icon: 'bi-chat-square-text', title: 'Get Insights', desc: 'Chat with AI, view analytics, and discover ways to save more money.' },
            ].map((item, i) => (
              <Col md={4} key={i}>
                <div className="text-center px-3">
                  <div className="position-relative d-inline-block mb-4">
                    <div
                      className="d-flex align-items-center justify-content-center rounded-circle mx-auto"
                      style={{
                        width: 80,
                        height: 80,
                        background: 'var(--gradient-primary)',
                        fontSize: '1.75rem',
                        color: 'white',
                      }}
                    >
                      <i className={`bi ${item.icon}`}></i>
                    </div>
                    <span
                      className="position-absolute fw-bold font-display"
                      style={{
                        top: -8,
                        right: -8,
                        background: 'var(--accent)',
                        color: 'white',
                        width: 28,
                        height: 28,
                        borderRadius: '50%',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '0.7rem',
                      }}
                    >
                      {item.step}
                    </span>
                  </div>
                  <h5 className="fw-bold mb-2">{item.title}</h5>
                  <p className="text-muted" style={{ fontSize: '0.9rem' }}>{item.desc}</p>
                </div>
              </Col>
            ))}
          </Row>
        </Container>
      </section>

      {/* CTA Section */}
      <section className="section-padding text-center" style={{ background: 'var(--gradient-hero)' }}>
        <Container>
          <div className="py-4">
            <h2 className="display-5 fw-bold text-white mb-3">
              Ready to Master Your Finances?
            </h2>
            <p className="fs-5 mb-4 mx-auto" style={{ maxWidth: '500px', color: 'rgba(255,255,255,0.7)' }}>
              Join thousands who are already using MoneyMate to track, analyze, and optimize their spending.
            </p>
            <Link to="/login" className="btn btn-gradient btn-lg px-5">
              Start Free Today <i className="bi bi-arrow-right ms-2"></i>
            </Link>
          </div>
        </Container>
      </section>
    </>
  )
}
