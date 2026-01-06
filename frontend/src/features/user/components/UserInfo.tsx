import { useUser } from "../hooks/useUser";

export function UserInfo() {
  const { user, loadUser, loading } = useUser();

  if (!user) {
    return (
      <div>
        <p>No user data loaded</p>
        <button onClick={loadUser} disabled={loading}>
          {loading ? "Loading..." : "Load User Info"}
        </button>
      </div>
    );
  }

  return (
    <div>
      <h3>/users/me</h3>
      <pre
        style={{
          background: "#eef",
          padding: 16,
          marginTop: 16,
          maxWidth: 700,
          overflowX: "auto",
        }}
      >
        {JSON.stringify(user, null, 2)}
      </pre>
      <button onClick={loadUser} disabled={loading} style={{ marginTop: 8 }}>
        {loading ? "Refreshing..." : "Refresh User Info"}
      </button>
    </div>
  );
}
