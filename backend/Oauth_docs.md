# FastAPI OAuth 2.0 Authentication System

A production-ready, secure authentication system implementing OAuth 2.0 with Google login, JWT tokens, and refresh token rotation.

## 🚀 Features

- ✅ **Google OAuth 2.0** authentication
- ✅ **JWT-based** access and refresh tokens
- ✅ **Token rotation** on refresh
- ✅ **HTTP-only secure cookies** option
- ✅ **Authorization header** support
- ✅ **CSRF protection** with state parameter
- ✅ **Database-tracked** refresh tokens
- ✅ **Token revocation** (logout from all devices)
- ✅ **PostgreSQL** with SQLAlchemy ORM
- ✅ **Alembic** database migrations
- ✅ **Pydantic** validation
- ✅ **Clean architecture** with service layer
- ✅ **Type hints** throughout
- ✅ **Production-ready** security practices

## 📁 Project Structure

```
fastapi-oauth-auth/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── config/
│   │   ├── settings.py         # Pydantic settings management
│   │   ├── db_config.py        # Database configuration
│   │   └── security.py         # JWT & OAuth utilities
│   ├── models/
│   │   └── user.py             # SQLAlchemy models
│   ├── schemas/
│   │   └── user.py             # Pydantic schemas
│   ├── api/
│   │   ├── auth.py             # Authentication routes
│   │   └── users.py            # User routes (protected)
│   ├── services/
│   │   ├── user_service.py     # User database operations
│   │   ├── google_oauth.py     # Google OAuth service
│   │   └── auth_dependencies.py # Auth dependencies
│   └── db/                     # Database utilities
├── alembic/
│   ├── env.py                  # Alembic environment
│   └── versions/               # Migration files
├── tests/                      # Test files
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
├── alembic.ini                 # Alembic configuration
├── API_DOCUMENTATION.md        # Detailed API docs
└── README.md                   # This file
```

## 🔧 Installation

### Prerequisites

- Python 3.9+
- PostgreSQL 12+
- Google Cloud Console project

### 1. Clone Repository

```bash
git clone <repository-url>
cd fastapi-oauth-auth
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Google OAuth

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Google+ API
4. Create OAuth 2.0 credentials:
   - Application type: Web application
   - Authorized redirect URIs: `http://localhost:8000/auth/google/callback`
5. Copy Client ID and Client Secret

### 5. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your values:

```env
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback

SECRET_KEY=your-secret-key-generate-with-openssl
DATABASE_URL=postgresql://user:password@localhost:5432/oauth_db

FRONTEND_URL=http://localhost:3000
```

Generate a secure SECRET_KEY:
```bash
openssl rand -hex 32
```

### 6. Setup Database

```bash
# Create database
createdb oauth_db

# Run migrations
alembic upgrade head
```

### 7. Run Application

```bash
# Development
uvicorn app.main:app --reload

# Production
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

Application will be available at: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## 🔐 Authentication Flow

### 1. User Login

```
User clicks "Login with Google"
    ↓
Frontend redirects to: GET /auth/google/login
    ↓
Backend generates CSRF state token
    ↓
Backend redirects to Google OAuth consent screen
    ↓
User authorizes application
    ↓
Google redirects to: GET /auth/google/callback?code=xxx&state=yyy
    ↓
Backend verifies state parameter (CSRF protection)
    ↓
Backend exchanges code for Google tokens
    ↓
Backend verifies Google ID token using public keys
    ↓
Backend creates/updates user in database
    ↓
Backend generates JWT access + refresh tokens
    ↓
Backend sets HTTP-only cookies OR returns tokens
    ↓
User redirected to frontend dashboard
```

### 2. Protected Route Access

```
User makes request to protected route
    ↓
Backend checks Authorization header OR cookies
    ↓
Backend verifies JWT access token
    ↓
Backend fetches user from database
    ↓
Backend returns requested data
```

### 3. Token Refresh

```
Access token expires
    ↓
Frontend sends refresh token to: POST /auth/refresh
    ↓
Backend verifies refresh token
    ↓
Backend checks token not revoked in database
    ↓
Backend generates new access + refresh tokens
    ↓
Backend revokes old refresh token
    ↓
Backend stores new refresh token
    ↓
Returns new tokens to frontend
```

## 🛡️ Security Features

### 1. CSRF Protection

- State parameter in OAuth flow
- Signed with JWT and time-limited
- Verified on callback

### 2. Token Security

- Access tokens: Short-lived (30 min default)
- Refresh tokens: Longer-lived (7 days default)
- Tokens signed with HS256
- Refresh tokens stored in database (revocable)
- Token rotation on refresh

### 3. Cookie Security

```python
response.set_cookie(
    key="access_token",
    value=token,
    httponly=True,      # Prevents XSS
    secure=True,        # HTTPS only (production)
    samesite="strict",  # CSRF protection
    max_age=1800        # 30 minutes
)
```

### 4. Google Token Verification

- ID token verified using Google's public keys
- Issuer verification
- Audience verification (client ID match)

### 5. Database Security

- Passwords never stored for OAuth users
- Minimal data storage (email, name, picture)
- User IDs are UUIDs
- Refresh tokens can be revoked
- Soft delete for users (deactivation)

## 📚 API Usage

### Authentication with Header

```python
import requests

# Login flow (manual browser step)
# After OAuth: you'll have access_token

headers = {
    "Authorization": f"Bearer {access_token}"
}

# Get current user
response = requests.get(
    "http://localhost:8000/users/me",
    headers=headers
)
```

### Authentication with Cookies

```python
import requests

session = requests.Session()

# After OAuth, cookies are set automatically

# Get current user (cookies sent automatically)
response = session.get("http://localhost:8000/users/me")
```

### JavaScript/Frontend

```javascript
// After OAuth login, store tokens
localStorage.setItem('access_token', token);

// Make authenticated request
fetch('http://localhost:8000/users/me', {
  headers: {
    'Authorization': `Bearer ${localStorage.getItem('access_token')}`
  }
})
.then(res => res.json())
.then(data => console.log(data));

// Or with cookies
fetch('http://localhost:8000/users/me', {
  credentials: 'include'  // Include cookies
})
.then(res => res.json())
.then(data => console.log(data));
```

## 🧪 Testing

### Manual Testing

1. Start application: `uvicorn app.main:app --reload`
2. Open browser: `http://localhost:8000/auth/google/login`
3. Complete Google OAuth flow
4. You'll be redirected with cookies set
5. Test protected route: `http://localhost:8000/users/me`

### cURL Testing

```bash
# 1. Login (browser step - get access_token)

# 2. Get current user
curl -X GET "http://localhost:8000/users/me" \
  -H "Authorization: Bearer <access_token>"

# 3. Refresh token
curl -X POST "http://localhost:8000/auth/refresh" \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "<refresh_token>"}'

# 4. Logout
curl -X POST "http://localhost:8000/auth/logout" \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "<refresh_token>"}'
```

### Postman Collection

Import the included Postman collection for testing all endpoints.

See `API_DOCUMENTATION.md` for detailed testing guide.

## 🚀 Production Deployment

### Environment Configuration

```env
# Production settings
ENVIRONMENT=production
SECURE_COOKIES=True
SAMESITE_COOKIES=strict
FRONTEND_URL=https://yourdomain.com
BACKEND_URL=https://api.yourdomain.com
GOOGLE_REDIRECT_URI=https://api.yourdomain.com/auth/google/callback
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/oauth_db
    depends_on:
      - db
    env_file:
      - .env

  db:
    image: postgres:15
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: oauth_db
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 🔄 Database Migrations

### Create Migration

```bash
alembic revision --autogenerate -m "description"
```

### Apply Migrations

```bash
alembic upgrade head
```

### Rollback

```bash
alembic downgrade -1
```

## 📊 Architecture Decisions

### Why JWT?

- Stateless authentication
- Scalable across multiple servers
- Industry standard
- Easy to implement in any language

### Why Refresh Tokens in Database?

- Allows token revocation
- Session management (logout from all devices)
- Better security than pure JWT
- Compliance with security best practices

### Why Both Cookie and Header Auth?

- Flexibility for different clients
- Cookies for web apps (better security)
- Headers for mobile/API clients
- Supports gradual migration

### Service Layer Pattern

- Separates business logic from routes
- Easier testing
- Reusable code
- Better maintainability

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit pull request

## 📝 License

MIT License - See LICENSE file for details

## 🆘 Support

For issues and questions:
- Open an issue on GitHub
- Check API_DOCUMENTATION.md for detailed guides
- Review FastAPI docs: https://fastapi.tiangolo.com/

## 🔗 Links

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Google OAuth 2.0](https://developers.google.com/identity/protocols/oauth2)
- [JWT.io](https://jwt.io/)
- [SQLAlchemy Documentation](https://www.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)

---

Built with ❤️ using FastAPI
