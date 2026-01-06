// src/features/auth/components/SSOButtons.tsx

import { startSSO } from "../../../api/auth";
import { SSO_PROVIDERS } from "../constants";

export default function SSOButtons() {
  return (
    <>
      <h2>Login (SSO)</h2>

      <button onClick={() => startSSO(SSO_PROVIDERS.google)}>
        Sign in with Google
      </button>

      <br /><br />
{/* 
      <button onClick={() => startSSO(SSO_PROVIDERS.microsoft)}>
        Sign in with Microsoft
      </button> */}
    </>
  );
}
