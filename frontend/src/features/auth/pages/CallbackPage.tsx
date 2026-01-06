// src/features/auth/pages/CallbackPage.tsx

import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

export default function CallbackPage() {
  const navigate = useNavigate();
  const { loginWithSSO } = useAuth();

  const [error, setError] = useState<string | null>(null);
  const hasAttempted = useRef(false);

  useEffect(() => {
    if (hasAttempted.current) return;
    hasAttempted.current = true;

    async function run() {
      const params = new URLSearchParams(window.location.search);

      const code = params.get("code");
      const errorParam = params.get("error");

      if (errorParam) {
        setError(`SSO authentication failed: ${errorParam}`);
        return;
      }

      if (!code) {
        setError("Missing authorization code from SSO provider");
        return;
      }

      // Provider is known because your app initiated the redirect
      const provider = "google"; // or derive from route/state if needed later

      try {
        await loginWithSSO(provider, code);
        navigate("/");
      } catch (err) {
        setError(
          `SSO login failed: ${
            err instanceof Error ? err.message : "Unknown error"
          }`
        );
      }
    }

    run();
  }, [loginWithSSO, navigate]);

  if (error) {
    return (
      <div style={{ padding: 40, fontFamily: "sans-serif" }}>
        <h2>SSO Error</h2>
        <p style={{ color: "red" }}>{error}</p>
        <button onClick={() => navigate("/")}>Return to Home</button>
      </div>
    );
  }

  return (
    <div style={{ padding: 40, fontFamily: "sans-serif" }}>
      <p>Signing you in…</p>
    </div>
  );
}
