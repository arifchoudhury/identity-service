# Auth BFF – Backend

**Authentication Backend-for-Frontend (BFF) service** for secure authentication with multiple identity providers.

## What is an Auth BFF?

This service acts as a security layer between your frontend and identity providers:

1. **Verifies user identity** via external providers (Google Cloud Identity Platform, local users)
2. **Exchanges external tokens** for your own BFF-issued JWT tokens
3. **Issues RS256-signed JWTs** with custom claims for your application
4. **Exposes JWKS endpoint** so downstream APIs can validate tokens independently

### Why BFF Pattern?

- 🔒 **Centralized security** - One service handles all authentication logic
- 🔑 **Token control** - You control token format, claims, and lifecycle
- 🚫 **No external token exposure** - Frontend never sees provider tokens
- ✅ **Easy validation** - Downstream APIs validate via JWKS without provider dependencies

---

## Architecture

```
┌──────────┐    ┌─────────────┐    ┌──────────────────┐
│ Frontend │───▶│  Auth BFF   │───▶│ Identity Provider│
│          │◀───│  (This API) │◀───│ (GCIP / Local)   │
└──────────┘    └─────────────┘    └──────────────────┘
                       │
                       ▼
                ┌─────────────┐
                │ Your APIs   │ (validates via JWKS)
                └─────────────┘
```

### Supported Identity Providers

| Provider | Type | Features | Status |
|----------|------|----------|--------|
| **Local** | In-memory | Email/password, bcrypt hashing | ✅ Working |
| **GCIP** | Google Cloud | Email/password, Google OAuth SSO | ✅ Working |
---

## Features

### Authentication Endpoints

- `POST /auth/login` - Email/password authentication
- `POST /auth/refresh` - Refresh access token using refresh token
- `POST /auth/logout` - Invalidate refresh token
- `GET /auth/sso/{provider}` - Get OAuth authorization URL
- `POST /auth/sso/exchange` - Exchange OAuth code for tokens

### User Endpoints

- `GET /users/me` - Get current authenticated user info

### Public Endpoints

- `GET /auth/.well-known/jwks.json` - JSON Web Key Set for token verification

### Token Specification

**Access Token (JWT):**
```json
{
  "sub": "user_id",
  "email": "user@example.com",
  "iss": "auth.yourapp.com",
  "aud": "api.yourapp.com",
  "iat": 1704556800,
  "exp": 1704557700
}
```
- Algorithm: `RS256`
- Default TTL: `900 seconds (15 minutes)`
- Header includes `kid` for key rotation

**Refresh Token:**
- SHA256-hashed secure random string
- Default TTL: `2592000 seconds (30 days)`
- Single-use (invalidated on refresh)

---

## Prerequisites

- **Python 3.13**
- **Poetry** (dependency management)
- **Docker** (optional, for containerized deployment)
- **Google Cloud Project** (if using GCIP)

---

## Quick Start

### 1. Install Dependencies

```bash
cd backend

# Configure Poetry to use in-project virtualenv (recommended)
poetry config virtualenvs.in-project true

# Install all dependencies
poetry install
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env
```

### 3. Generate RSA Key Pair

```bash
# Generate private key
openssl genrsa -out private_key.pem 2048

# View private key (for JWT_PRIVATE_KEY in .env)
cat private_key.pem

# Or base64 encode it (recommended)
base64 -i private_key.pem | tr -d '\n'

# Extract public key (optional - JWKS endpoint generates this)
openssl rsa -in private_key.pem -pubout -out public_key.pem
```

**Add to `.env`:**
```bash
JWT_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA...
-----END RSA PRIVATE KEY-----"
```

Or use base64-encoded format:
```bash
JWT_PRIVATE_KEY=LS0tLS1CRUdJTiBSU0EgUFJ...
```

### 4. Start the Server

```bash
poetry run uvicorn app.main:app --reload --port 8000
```

The API will be available at:
- **API:** http://localhost:8000
- **Swagger UI:** http://localhost:8000/docs
- **JWKS Endpoint:** http://localhost:8000/auth/.well-known/jwks.json
---

## Identity Provider Setup

### Option 1: Local Provider (Development)

No setup required! Uses in-memory user store.

**Test Credentials:**
```
Email: admin@demo.com
Password: password123

Email: user@demo.com
Password: password123
```

**Test Authentication:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@demo.com",
    "password": "password123"
  }'
```

### Option 2: Google Cloud Identity Platform (GCIP)

#### Prerequisites
1. Google Cloud Project
2. Identity Platform enabled
3. OAuth 2.0 credentials configured

#### Setup Steps

**1. Enable Identity Platform:**
```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud services enable identitytoolkit.googleapis.com
```

**2. Create OAuth 2.0 Client:**
- Go to [Google Cloud Console → APIs & Services → Credentials](https://console.cloud.google.com/apis/credentials)
- Click **Create Credentials → OAuth 2.0 Client ID**
- Application type: **Web application**
- Authorized redirect URIs:
  - `http://localhost:5173/sso/callback` (development)


**3. Enable Email/Password Provider:**
- Go to [Identity Platform → Providers]
- Enable **Email/Password** provider
- Create test users via console or API

**4. Get API Key:**
- Go to [Google Cloud Console → APIs & Services → Credentials]
- Find your **API Key** or create a new one
- Restrict to Identity Toolkit API (recommended)

**5. Configure `.env`:**
```bash
AUTH_PROVIDER=gcip
GCIP_PROJECT_ID=your-project-id
GCIP_API_KEY=AIzaSy...
GCIP_OAUTH_CLIENT_ID=123456789.apps.googleusercontent.com
GCIP_OAUTH_CLIENT_SECRET=GOCSPX-...
SSO_REDIRECT_URI=http://localhost:5173/sso/callback
```

**6. Authenticate (for local development):**
```bash
gcloud auth application-default login
```

#### Testing GCIP

**Email/Password Login:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testPassword123"
  }'
```

**OAuth SSO Flow:**
```bash
# 1. Get authorization URL
curl http://localhost:8000/auth/sso/google

# 2. Open returned URL in browser
# 3. After Google authentication, you'll be redirected with a code
# 4. Exchange code for tokens
curl -X POST http://localhost:8000/auth/sso/exchange \
  -H "Content-Type: application/json" \
  -d '{
    "provider": "google",
    "code": "4/0AQl..."
  }'
```

### 5. Validate Tokens (Downstream APIs)

Your downstream APIs can validate BFF tokens using the public JWKS endpoint:

```python
# Example: Validate token in another API
import jwt
from jwt import PyJWKClient

jwks_client = PyJWKClient("http://localhost:8000/auth/.well-known/jwks.json")

def validate_token(token: str):
    signing_key = jwks_client.get_signing_key_from_jwt(token)
    
    payload = jwt.decode(
        token,
        signing_key.key,
        algorithms=["RS256"],
        audience="api.yourapp.com",  # Must match JWT_AUDIENCE
        issuer="auth.yourapp.com"    # Must match JWT_ISSUER
    )
    
    return payload  # {"sub": "user_123", "email": "user@example.com", ...}
```

---

**Domain-Driven Design (DDD) Structure:**
- **Domain:** Core business logic and interfaces
- **Application:** Use cases and orchestration
- **Infrastructure:** External integrations (identity providers, databases)
- **Presentation:** API endpoints and request/response models
