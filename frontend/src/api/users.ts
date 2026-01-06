import type { User } from "@/features/user/types";
import { fetchWithAuth } from "./fetchWithAuth";

export async function getMe(): Promise<User> {
  const res = await fetchWithAuth("/users/me");

  if (!res.ok) {
    throw new Error("Failed to fetch user");
  }

  return res.json();
}