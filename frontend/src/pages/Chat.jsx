import { useState, useRef, useEffect } from 'react'
import { Container, Row, Col, Card } from 'react-bootstrap'
import ReactMarkdown from 'react-markdown'
import { chatAPI } from '../services/api'
import { useAuth } from '../context/AuthContext'

const suggestedPrompts = [
  { icon: 'bi-bar-chart', text: 'Show my spending summary' },
  { icon: 'bi-cart', text: 'What are my top expenses?' },
  { icon: 'bi-piggy-bank', text: 'How can I save more?' },
  { icon: 'bi-calendar-month', text: 'Monthly breakdown please' },
]

export default function Chat() {
  const { user } = useAuth()
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    inputRef.current?.focus()
  }, [])

  const sendMessage = async (text = null) => {
    const messageText = text || input.trim()
    if (!messageText || loading) return

    const userMessage = { role: 'user', content: messageText }
    setMessages((prev) => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const userId = user?.id || 'default'
      const { data } = await chatAPI.send(messageText, sessionId, userId)

      if (data.session_id) {
        setSessionId(data.session_id)
      }

      const aiMessage = { role: 'ai', content: data.response }
      setMessages((prev) => [...prev, aiMessage])
    } catch (err) {
      const errorMessage = {
        role: 'ai',
        content: 'Sorry, I encountered an error. Please try again.',
        isError: true,
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setLoading(false)
      inputRef.current?.focus()
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const clearChat = () => {
    setMessages([])
    setSessionId(null)
  }

  return (
    <>
      <div className="page-header" style={{ paddingBottom: '1.5rem' }}>
        <Container>
          <div className="d-flex justify-content-between align-items-center">
            <div>
              <h2 className="fw-bold mb-1">
                <i className="bi bi-chat-dots me-2"></i> AI Financial Assistant
              </h2>
              <p className="mb-0 opacity-75">Ask anything about your transactions and finances</p>
            </div>
            {messages.length > 0 && (
              <button className="btn btn-outline-light btn-sm" onClick={clearChat}>
                <i className="bi bi-arrow-counterclockwise me-1"></i> New Chat
              </button>
            )}
          </div>
        </Container>
      </div>

      <Container className="pb-4">
        <Row className="justify-content-center">
          <Col lg={10} xl={8}>
            <Card className="border-0 shadow-sm" style={{ borderRadius: 'var(--radius-xl)', overflow: 'hidden' }}>
              <div className="chat-container">
                {/* Messages */}
                <div className="chat-messages">
                  {messages.length === 0 ? (
                    <div className="text-center py-5">
                      <div
                        className="d-inline-flex align-items-center justify-content-center rounded-circle mb-4"
                        style={{ width: 80, height: 80, background: 'var(--gradient-primary)', color: 'white', fontSize: '2rem' }}
                      >
                        <i className="bi bi-robot"></i>
                      </div>
                      <h4 className="fw-bold mb-2">How can I help you today?</h4>
                      <p className="text-muted mb-4" style={{ maxWidth: 400, margin: '0 auto' }}>
                        I can analyze your transactions, show spending patterns, and help you manage your finances better.
                      </p>

                      <Row className="g-2 justify-content-center">
                        {suggestedPrompts.map((prompt, i) => (
                          <Col xs="auto" key={i}>
                            <button
                              className="btn btn-light border px-3 py-2 d-flex align-items-center gap-2"
                              style={{ borderRadius: 'var(--radius)', fontSize: '0.85rem' }}
                              onClick={() => sendMessage(prompt.text)}
                            >
                              <i className={`bi ${prompt.icon} text-primary`}></i>
                              {prompt.text}
                            </button>
                          </Col>
                        ))}
                      </Row>
                    </div>
                  ) : (
                    <>
                      {messages.map((msg, i) => (
                        <div
                          key={i}
                          className={`d-flex ${msg.role === 'user' ? 'justify-content-end' : 'justify-content-start'}`}
                        >
                          {msg.role === 'ai' && (
                            <div
                              className="flex-shrink-0 me-2 d-flex align-items-end"
                            >
                              <div
                                className="d-flex align-items-center justify-content-center rounded-circle"
                                style={{
                                  width: 32,
                                  height: 32,
                                  background: msg.isError ? 'rgba(239,68,68,0.1)' : 'var(--gradient-primary)',
                                  color: msg.isError ? 'var(--danger)' : 'white',
                                  fontSize: '0.8rem',
                                }}
                              >
                                <i className={`bi ${msg.isError ? 'bi-exclamation-triangle' : 'bi-robot'}`}></i>
                              </div>
                            </div>
                          )}

                          <div className={`chat-bubble ${msg.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-ai'}`}>
                            {msg.role === 'ai' ? (
                              <div className="markdown-content">
                                <ReactMarkdown>{msg.content}</ReactMarkdown>
                              </div>
                            ) : (
                              msg.content
                            )}
                          </div>
                        </div>
                      ))}

                      {loading && (
                        <div className="d-flex justify-content-start">
                          <div className="me-2 d-flex align-items-end">
                            <div
                              className="d-flex align-items-center justify-content-center rounded-circle"
                              style={{ width: 32, height: 32, background: 'var(--gradient-primary)', color: 'white', fontSize: '0.8rem' }}
                            >
                              <i className="bi bi-robot"></i>
                            </div>
                          </div>
                          <div className="chat-bubble chat-bubble-ai">
                            <div className="typing-indicator">
                              <span></span>
                              <span></span>
                              <span></span>
                            </div>
                          </div>
                        </div>
                      )}
                    </>
                  )}
                  <div ref={messagesEndRef} />
                </div>

                {/* Input Area */}
                <div className="chat-input-area">
                  <div className="d-flex gap-2 align-items-end">
                    <textarea
                      ref={inputRef}
                      className="chat-input form-control flex-grow-1"
                      placeholder="Ask about your finances..."
                      value={input}
                      onChange={(e) => setInput(e.target.value)}
                      onKeyDown={handleKeyDown}
                      rows={1}
                      disabled={loading}
                      style={{
                        minHeight: '48px',
                        maxHeight: '120px',
                        overflow: 'auto',
                      }}
                    />
                    <button
                      className="btn btn-gradient d-flex align-items-center justify-content-center flex-shrink-0"
                      onClick={() => sendMessage()}
                      disabled={!input.trim() || loading}
                      style={{ width: 48, height: 48, padding: 0, borderRadius: 'var(--radius)' }}
                    >
                      <i className="bi bi-send"></i>
                    </button>
                  </div>
                  <div className="text-center mt-2">
                    <small className="text-muted">
                      <i className="bi bi-info-circle me-1"></i>
                      AI can make mistakes. Verify important financial information.
                    </small>
                  </div>
                </div>
              </div>
            </Card>
          </Col>
        </Row>
      </Container>
    </>
  )
}
