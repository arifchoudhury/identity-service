export type AuthResponse = {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export type LoginCredentials = {
  email: string;
  password: string;
}

export type RefreshTokenRequest = {
  refresh_token: string;
}

export type RefreshTokenResponse = {
  access_token: string;
  expires_in: number;
}

export type SSOAuthUrlResponse = {
  auth_url: string;
}

export type SSOExchangeRequest = {
  provider: string;
  access_token: string;
}
