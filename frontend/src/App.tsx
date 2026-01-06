import { Routes, Route } from "react-router-dom";
import { useAuth } from "./features/auth/hooks/useAuth";
import { LoginForm } from "./features/auth/components/LoginForm";
import SSOButtons from "./features/auth/components/SSOButtons";
import { UserProfile } from "./features/auth/components/UserProfile";
import CallbackPage from "./features/auth/pages/CallbackPage";

function HomePage() {
  const { auth } = useAuth();

  return (
    <div style={{ padding: 40, fontFamily: "sans-serif" }}>
      <h1>Auth BFF Demo</h1>

      {!auth ? (
        <>
          <LoginForm />
          <hr style={{ margin: "24px 0" }} />
          <SSOButtons />
        </>
      ) : (
        <UserProfile />
      )}
    </div>
  );
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/sso/callback" element={<CallbackPage />} />
    </Routes>
  );
}

export default App;
