import { useAuth } from "@/features/auth/hooks/useAuth";

export function useUser() {
  const { user, loadUser, loading } = useAuth();

  return {
    user,
    loadUser,
    loading,
  };
}
