import { createContext, useState, useEffect, type ReactNode } from "react";
import type { AuthResponse } from "@/features/auth/types";
import type { User } from "@/features/user/types";
import { authStorage } from "@/lib/storage";
import * as authApi from "@/api/auth";
import * as userApi from "@/api/users";

interface AuthContextType {
  auth: AuthResponse | null;
  user: User | null;
  loading: boolean;
  error: string | null;

  login: (email: string, password: string) => Promise<void>;
  loginWithSSO: (provider: string, code: string) => Promise<void>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;

  startSSO: (provider: string) => void;
  clearError: () => void;
  loadUser: () => Promise<void>;
}

export const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [auth, setAuth] = useState<AuthResponse | null>(authStorage.get());
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  /**
   * Load user whenever auth becomes available
   */
  useEffect(() => {
    if (auth && !user) {
      loadUser();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [auth]);

  async function loadUser() {
    try {
      const userData = await userApi.getMe();
      setUser(userData);
    } catch (err) {
      console.error("Failed to load user", err);
      // Auth is no longer valid
      authStorage.remove();
      setAuth(null);
      setUser(null);
    }
  }

  async function login(email: string, password: string) {
    try {
      setLoading(true);
      setError(null);

      const response = await authApi.login(email, password);

      authStorage.set(response);
      setAuth(response);
      setUser(null); // will be reloaded
    } catch (err) {
      setError("Login failed. Please check your credentials.");
      throw err;
    } finally {
      setLoading(false);
    }
  }

  async function loginWithSSO(provider: string, code: string) {
    try {
      setLoading(true);
      setError(null);

      const response = await authApi.exchangeSSO(provider, code);

      authStorage.set(response);
      setAuth(response);
      setUser(null); // trigger reload
    } catch (err) {
      setError("SSO login failed.");
      throw err;
    } finally {
      setLoading(false);
    }
  }

  async function logout() {
    try {
      setLoading(true);

      const refreshToken = authStorage.getRefreshToken();
      if (refreshToken) {
        await authApi.logout(refreshToken);
      }
    } catch (err) {
      console.error("Logout error", err);
    } finally {
      authStorage.remove();
      setAuth(null);
      setUser(null);
      setLoading(false);
    }
  }

  async function refresh() {
    try {
      setLoading(true);
      setError(null);

      const refreshToken = authStorage.getRefreshToken();
      if (!refreshToken || !auth) {
        throw new Error("No refresh token");
      }

      const response = await authApi.refresh(refreshToken);

      const updatedAuth: AuthResponse = {
        ...auth,
        access_token: response.access_token,
      };

      authStorage.set(updatedAuth);
      setAuth(updatedAuth);
    } catch (err) {
      setError("Session expired. Please log in again.");
      await logout();
      throw err;
    } finally {
      setLoading(false);
    }
  }

  function startSSO(provider: string) {
    authApi.startSSO(provider);
  }

  function clearError() {
    setError(null);
  }

  return (
    <AuthContext.Provider
      value={{
        auth,
        user,
        loading,
        error,
        login,
        loginWithSSO,
        logout,
        refresh,
        startSSO,
        clearError,
        loadUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}
