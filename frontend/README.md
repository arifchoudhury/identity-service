# Auth BFF – Frontend

**React + TypeScript + Vite frontend** for the Auth BFF authentication system.

## What is this?

This is a feature-based React application that demonstrates authentication with the Auth BFF backend:

1. **Email/password login** with local or GCIP providers
2. **Google OAuth SSO** authentication flow
3. **Token management** (access + refresh tokens)
4. **Protected routes** and user session management
5. **Type-safe API calls** with TypeScript

### Key Features

- 🎯 **Feature-based architecture** - Organized by domain (auth, user, etc.)
- 🔐 **Centralized auth state** - `AuthContext` manages authentication
- 🔄 **Automatic token refresh** - Seamless token renewal on API calls
- 📦 **Storage abstraction** - Easy to swap localStorage for cookies
- ✅ **Type safety** - Full TypeScript coverage with shared types

---

## Architecture

```
┌──────────┐    ┌─────────────┐    ┌──────────────────┐
│ Frontend │───▶│  Auth BFF   │───▶│ Identity Provider│
│ (Vite +  │◀───│   Backend   │◀───│ (GCIP / Local)   │
│  React)  │    │             │    │                  │
└──────────┘    └─────────────┘    └──────────────────┘
```

**Authentication Flow:**
1. User clicks "Login with Google"
2. Frontend requests OAuth URL from backend
3. User authenticates with Google
4. Google redirects back with authorization code
5. Frontend sends code to backend
6. Backend validates with Google and issues BFF tokens
7. Frontend stores tokens and loads user data

---

## Prerequisites

- **Node.js 18+**
- **npm** or **yarn**
- **Auth BFF Backend** running on `http://localhost:8000`

---

## Quick Start

### 1. Install Dependencies

```bash
cd frontend

# Install packages
npm install
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env
```

**Edit `.env`:**
```bash
VITE_API_BASE_URL=http://localhost:8000
```

### 3. Start Development Server

```bash
npm run dev
```

The app will be available at:
- **Frontend:** http://localhost:5173
- **Vite HMR:** Hot module replacement enabled

---

## Authentication Setup

### Option 1: Local Provider (Development)

No additional setup! Use test credentials from backend:

**Test Credentials:**
```
Email: admin@demo.com
Password: password123

Email: user@demo.com  
Password: password123
```

1. Open http://localhost:5173
2. Enter test credentials
3. Click "Login"

### Option 2: Google OAuth SSO (GCIP)

**Prerequisites:**
- Backend configured with GCIP (see backend README)
- OAuth redirect URI set to `http://localhost:5173/sso/callback`

**Usage:**
1. Open http://localhost:5173
2. Click "Login with Google"
3. Authenticate with Google account
4. Redirected back with tokens

---

## Development

### Available Scripts

```bash
# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint
```

## Security Considerations

### Token Storage

✅ **Currently:** localStorage (simple, works for demo)
⚠️ **Production:** Consider HttpOnly cookies

**Why cookies for production?**
- Not accessible to JavaScript (XSS protection)
- Automatically sent with requests
- Can set Secure and SameSite flags

```

### CORS

Frontend must match backend's `CORS_ALLOWED_ORIGINS`:

```bash
# Backend .env
CORS_ALLOWED_ORIGINS=["http://localhost:5173"]
```

### HTTPS in Production

- Always use HTTPS for token transmission
- OAuth redirect URIs must use HTTPS
- Set `Secure` flag on cookies

---