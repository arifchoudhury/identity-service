import type { AuthResponse } from "@/features/auth/types";
import { STORAGE_KEYS } from "./constants";

export const authStorage = {
  get: (): AuthResponse | null => {
    const data = localStorage.getItem(STORAGE_KEYS.AUTH_RESPONSE);
    return data ? JSON.parse(data) : null;
  },

  set: (auth: AuthResponse): void => {
    localStorage.setItem(STORAGE_KEYS.AUTH_RESPONSE, JSON.stringify(auth));
  },

  remove: (): void => {
    localStorage.removeItem(STORAGE_KEYS.AUTH_RESPONSE);
  },

  getAccessToken: (): string | null => {
    const auth = authStorage.get();
    return auth?.access_token || null;
  },

  getRefreshToken: (): string | null => {
    const auth = authStorage.get();
    return auth?.refresh_token || null;
  },
};
