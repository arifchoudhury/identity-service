# Identity service

**Full-stack authentication system** using the Backend-for-Frontend (BFF) pattern.

## What is Identity Service?

A complete authentication solution that separates security concerns from your main application:

- **Backend (FastAPI + Python):** Handles authentication with multiple identity providers, issues JWT tokens
- **Frontend (React + TypeScript + Vite):** Clean authentication UI with SSO support
- **BFF Pattern:** Backend acts as a security gateway, issuing its own tokens instead of exposing provider tokens