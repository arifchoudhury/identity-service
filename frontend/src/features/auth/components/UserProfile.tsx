import { useAuth } from "../hooks/useAuth";
import { UserInfo } from "@/features/user/components/UserInfo";

export function UserProfile() {
  const { auth, logout, refresh, loading, error } = useAuth();

  async function handleRefresh() {
    try {
      await refresh();
    } catch {
      // Error handled in context
    }
  }

  return (
    <div>
      <h2>Logged in</h2>

      <button onClick={logout} disabled={loading}>
        Logout
      </button>
      <button onClick={handleRefresh} style={{ marginLeft: 8 }} disabled={loading}>
        Refresh token
      </button>

      <h3>Auth Response</h3>
      <pre
        style={{
          background: "#f5f5f5",
          padding: 16,
          marginTop: 16,
          maxWidth: 700,
          overflowX: "auto",
        }}
      >
        {JSON.stringify(auth, null, 2)}
      </pre>

      <UserInfo />

      {error && <p style={{ color: "red" }}>{error}</p>}
    </div>
  );
}
