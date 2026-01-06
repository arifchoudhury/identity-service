import type { AuthResponse, RefreshTokenResponse, SSOAuthUrlResponse } from "@/features/auth/types";
import { API_BASE_URL } from "@/lib/constants";

export async function login(email: string, password: string): Promise<AuthResponse> {
  const res = await fetch(`${API_BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });

  if (!res.ok) {
    throw new Error("Login failed");
  }

  return res.json();
}

export async function logout(refreshToken: string): Promise<void> {
  const res = await fetch(`${API_BASE_URL}/auth/logout`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      refresh_token: refreshToken,
    }),
  });

  if (!res.ok) {
    throw new Error("Logout failed");
  }
}

export async function refresh(refreshToken: string): Promise<RefreshTokenResponse> {
  const res = await fetch(`${API_BASE_URL}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });

  if (!res.ok) {
    throw new Error("Refresh failed");
  }

  return res.json();
}

export async function startSSO(provider: string) {
  const res = await fetch(`${API_BASE_URL}/auth/sso/${provider}`);

  if (!res.ok) {
    throw new Error("Failed to start SSO");
  }

  const data = await res.json();
  console.log(data.auth_url);
  window.location.href = data.auth_url;
}

export async function exchangeSSO(provider: string, code: string) {
  const res = await fetch(`${API_BASE_URL}/auth/sso/exchange`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ provider, code }),
  });

  if (!res.ok) {
    throw new Error("SSO exchange failed");
  }

  return res.json(); // { access_token, refresh_token, user }
}