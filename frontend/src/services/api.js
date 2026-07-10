import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Flag to prevent interceptor redirect during active login flow
let isLoginFlow = false
export const setLoginFlow = (val) => { isLoginFlow = val }

// Attach Authorization header from localStorage if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Auto-refresh on 401
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      try {
        const refreshToken = localStorage.getItem('refresh_token')
        const body = refreshToken ? { refresh_token: refreshToken } : {}

        const { data } = await axios.post(`${API_BASE}/auth/refresh`, body, {
          withCredentials: true,
        })

        localStorage.setItem('access_token', data.access_token)
        if (data.refresh_token) {
          localStorage.setItem('refresh_token', data.refresh_token)
        }

        originalRequest.headers.Authorization = `Bearer ${data.access_token}`
        return api(originalRequest)
      } catch {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')

        // Only hard-redirect if NOT in the middle of the login/callback flow
        if (!isLoginFlow) {
          window.location.href = '/login'
        }
      }
    }

    return Promise.reject(error)
  }
)

// ─── Auth API ────────────────────────────────────────────────────────
export const authAPI = {
  googleLogin: () => `${API_BASE}/auth/google/login`,
  register: (payload) =>
    api.post('/auth/register', {
      email: payload.email,
      password: payload.password,
      name: payload.name || undefined,
    }),
  login: (payload) =>
    api.post('/auth/login', {
      email: payload.email,
      password: payload.password,
    }),
  verify: () => api.get('/auth/verify'),
  refresh: (refreshToken) =>
    api.post('/auth/refresh', refreshToken ? { refresh_token: refreshToken } : {}),
  logout: (logoutAll = false) =>
    api.post(`/auth/logout?logout_all=${logoutAll}`),
}

// ─── Users API ───────────────────────────────────────────────────────
export const userAPI = {
  getMe: () => api.get('/users/me'),
  updateMe: (data) => api.put('/users/me', data),
  deleteMe: () => api.delete('/users/me'),
  getUser: (userId) => api.get(`/users/${userId}`),
}

// ─── PDF Upload API ──────────────────────────────────────────────────
export const pdfAPI = {
  upload: (file, userId = 'default', saveToDb = true) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('user_id', userId)
    formData.append('save_to_db', saveToDb.toString())
    return api.post('/pdf-upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

// ─── Chat API ────────────────────────────────────────────────────────
export const chatAPI = {
  send: (message, sessionId = null, userId = 'default') =>
    api.post('/chat', {
      message,
      session_id: sessionId,
      user_id: userId,
    }),
}

// ─── Dashboard API ────────────────────────────────────────────────────
export const dashboardAPI = {
  getDashboard: () => api.get('/dashboard'),
}

export default api
