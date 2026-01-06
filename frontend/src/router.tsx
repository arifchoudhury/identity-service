import { Routes, Route } from "react-router-dom";
import CallbackPage from "./features/auth/pages/CallbackPage";
import UserProfile from "./features/auth/components/UserProfile";

export default function Router() {
  return (
    <Routes>
      <Route path="/" element={<UserProfile />} />
      <Route path="/sso/callback" element={<CallbackPage />} />
    </Routes>
  );
}
