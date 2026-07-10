import { useState, useCallback } from 'react'
import { Container, Row, Col, Card, ProgressBar } from 'react-bootstrap'
import { Link } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import toast, { Toaster } from 'react-hot-toast'
import { pdfAPI } from '../services/api'
import { useAuth } from '../context/AuthContext'

export default function Upload() {
  const { user } = useAuth()
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [result, setResult] = useState(null)
  const [selectedFile, setSelectedFile] = useState(null)

  const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
    if (rejectedFiles.length > 0) {
      toast.error('Please upload a valid PDF file')
      return
    }
    if (acceptedFiles.length > 0) {
      setSelectedFile(acceptedFiles[0])
      setResult(null)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
  })

  const handleUpload = async () => {
    if (!selectedFile) {
      toast.error('Please select a file first')
      return
    }

    setUploading(true)
    setProgress(0)

    const progressInterval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 90) {
          clearInterval(progressInterval)
          return 90
        }
        return prev + Math.random() * 15
      })
    }, 500)

    try {
      const userId = user?.id || 'default'
      const { data } = await pdfAPI.upload(selectedFile, userId)
      clearInterval(progressInterval)
      setProgress(100)
      setResult(data)
      toast.success(data.message || 'Statement uploaded successfully!')
    } catch (err) {
      clearInterval(progressInterval)
      setProgress(0)
      toast.error(err.response?.data?.detail || 'Upload failed. Please try again.')
    } finally {
      setUploading(false)
    }
  }

  const resetUpload = () => {
    setSelectedFile(null)
    setResult(null)
    setProgress(0)
  }

  const formatSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B'
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB'
    return (bytes / 1048576).toFixed(1) + ' MB'
  }

  return (
    <>
      <Toaster position="top-right" />

      <div className="page-header">
        <Container>
          <h2 className="fw-bold mb-1">
            <i className="bi bi-cloud-upload me-2"></i> Upload Statement
          </h2>
          <p className="mb-0 opacity-75">Import your bank statement and let AI do the rest</p>
        </Container>
      </div>

      <Container className="pb-5">
        <Row className="justify-content-center">
          <Col lg={8}>
            {/* Upload Zone */}
            <Card className="border-0 shadow-sm mb-4" style={{ borderRadius: 'var(--radius-xl)' }}>
              <Card.Body className="p-4 p-md-5">
                <div
                  {...getRootProps()}
                  className={`upload-zone ${isDragActive ? 'dragging' : ''} ${selectedFile ? 'active' : ''}`}
                >
                  <input {...getInputProps()} />

                  {selectedFile ? (
                    <div>
                      <div
                        className="d-inline-flex align-items-center justify-content-center rounded-circle mb-3"
                        style={{ width: 72, height: 72, background: 'rgba(79,70,229,0.1)', color: 'var(--primary)', fontSize: '2rem' }}
                      >
                        <i className="bi bi-file-earmark-pdf"></i>
                      </div>
                      <h5 className="fw-bold mb-1">{selectedFile.name}</h5>
                      <p className="text-muted mb-0">{formatSize(selectedFile.size)}</p>
                    </div>
                  ) : (
                    <div>
                      <div
                        className="d-inline-flex align-items-center justify-content-center rounded-circle mb-3"
                        style={{
                          width: 72,
                          height: 72,
                          background: isDragActive ? 'rgba(79,70,229,0.15)' : 'var(--gray-100)',
                          color: isDragActive ? 'var(--primary)' : 'var(--gray-400)',
                          fontSize: '2rem',
                          transition: 'var(--transition)',
                        }}
                      >
                        <i className="bi bi-cloud-arrow-up"></i>
                      </div>
                      <h5 className="fw-bold mb-2">
                        {isDragActive ? 'Drop your file here' : 'Drag & drop your PDF'}
                      </h5>
                      <p className="text-muted mb-3">or click to browse your files</p>
                      <span className="badge bg-light text-muted px-3 py-2" style={{ borderRadius: 'var(--radius)' }}>
                        PDF files up to 10MB
                      </span>
                    </div>
                  )}
                </div>

                {/* Progress Bar */}
                {uploading && (
                  <div className="mt-4">
                    <div className="d-flex justify-content-between mb-2">
                      <span className="text-muted" style={{ fontSize: '0.85rem' }}>
                        <i className="bi bi-cpu me-1"></i> Processing with AI...
                      </span>
                      <span className="fw-semibold" style={{ fontSize: '0.85rem' }}>{Math.round(progress)}%</span>
                    </div>
                    <ProgressBar
                      now={progress}
                      animated={progress < 100}
                      variant="primary"
                      style={{ height: 8, borderRadius: 4 }}
                    />
                  </div>
                )}

                {/* Action Buttons */}
                <div className="d-flex gap-3 mt-4">
                  {selectedFile && !result && (
                    <>
                      <button
                        className="btn btn-gradient flex-grow-1"
                        onClick={handleUpload}
                        disabled={uploading}
                      >
                        {uploading ? (
                          <>
                            <span className="spinner-border spinner-border-sm me-2"></span>
                            Processing...
                          </>
                        ) : (
                          <>
                            <i className="bi bi-upload me-2"></i>
                            Upload & Analyze
                          </>
                        )}
                      </button>
                      <button
                        className="btn btn-outline-secondary"
                        onClick={resetUpload}
                        disabled={uploading}
                        style={{ borderRadius: 'var(--radius)' }}
                      >
                        <i className="bi bi-x-lg"></i>
                      </button>
                    </>
                  )}
                </div>

                {/* Result */}
                {result && (
                  <div
                    className="mt-4 p-4 rounded-3"
                    style={{
                      background: result.success ? 'rgba(16,185,129,0.05)' : 'rgba(239,68,68,0.05)',
                      border: `1px solid ${result.success ? 'rgba(16,185,129,0.2)' : 'rgba(239,68,68,0.2)'}`,
                      borderRadius: 'var(--radius-lg)',
                    }}
                  >
                    <div className="d-flex align-items-start gap-3">
                      <div
                        className="icon-circle flex-shrink-0"
                        style={{
                          width: 48,
                          height: 48,
                          background: result.success ? 'rgba(16,185,129,0.15)' : 'rgba(239,68,68,0.15)',
                          color: result.success ? 'var(--success)' : 'var(--danger)',
                          fontSize: '1.25rem',
                        }}
                      >
                        <i className={`bi ${result.success ? 'bi-check-circle' : 'bi-exclamation-circle'}`}></i>
                      </div>
                      <div>
                        <h6 className="fw-bold mb-1" style={{ color: result.success ? 'var(--success)' : 'var(--danger)' }}>
                          {result.success ? 'Upload Successful!' : 'Upload Failed'}
                        </h6>
                        <p className="text-muted mb-2" style={{ fontSize: '0.9rem' }}>{result.message}</p>
                        {result.transactions_count != null && (
                          <div className="d-flex gap-4">
                            <div>
                              <span className="fw-bold fs-5 gradient-text">{result.transactions_count}</span>
                              <span className="text-muted ms-1" style={{ fontSize: '0.8rem' }}>transactions found</span>
                            </div>
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="d-flex gap-2 mt-3">
                      <button className="btn btn-outline-gradient btn-sm" onClick={resetUpload}>
                        <i className="bi bi-plus-lg me-1"></i> Upload Another
                      </button>
                      {result.success && (
                        <Link to="/chat" className="btn btn-gradient btn-sm">
                          <i className="bi bi-chat-dots me-1"></i> Chat About Transactions
                        </Link>
                      )}
                    </div>
                  </div>
                )}
              </Card.Body>
            </Card>

            {/* Tips */}
            <Card className="border-0 shadow-sm" style={{ borderRadius: 'var(--radius-lg)' }}>
              <Card.Body className="p-4">
                <h6 className="fw-bold mb-3">
                  <i className="bi bi-lightbulb text-warning me-2"></i> Upload Tips
                </h6>
                <Row className="g-3">
                  {[
                    { icon: 'bi-filetype-pdf', text: 'Upload bank statements in PDF format' },
                    { icon: 'bi-file-earmark-check', text: 'Make sure the PDF is not password protected' },
                    { icon: 'bi-arrow-repeat', text: 'You can upload multiple statements over time' },
                    { icon: 'bi-robot', text: 'AI will auto-categorize your transactions' },
                  ].map((tip, i) => (
                    <Col xs={6} key={i}>
                      <div className="d-flex align-items-center gap-2">
                        <i className={`bi ${tip.icon} text-primary`}></i>
                        <span style={{ fontSize: '0.85rem' }}>{tip.text}</span>
                      </div>
                    </Col>
                  ))}
                </Row>
              </Card.Body>
            </Card>
          </Col>
        </Row>
      </Container>
    </>
  )
}
