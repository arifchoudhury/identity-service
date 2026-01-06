import type { AuthResponse } from "@/features/auth/types";
import { API_BASE_URL } from "@/lib/constants";
import { authStorage } from "@/lib/storage";
import { refresh } from "./auth";

export async function fetchWithAuth(
  path: string,
  options: RequestInit = {}
): Promise<Response> {
  const auth = authStorage.get();

  if (!auth?.access_token || !auth?.refresh_token) {
    throw new Error("Not authenticated");
  }

  // mark request as not retried
  const hasRetried = (options as any)._retried;

  let res = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      ...(options.headers || {}),
      Authorization: `Bearer ${auth.access_token}`,
    },
  });

  // Only retry ONCE
  if (res.status === 401 && !hasRetried) {
    try {
      const refreshed = await refresh(auth.refresh_token);

      const updatedAuth: AuthResponse = {
        ...auth,
        access_token: refreshed.access_token,
      };

      authStorage.set(updatedAuth);

      return fetchWithAuth(path, {
        ...options,
        _retried: true, // 👈 critical
      });
    } catch (err) {
      // refresh failed → session is dead
      authStorage.remove();
      throw new Error("Session expired");
    }
  }

  return res;
}
