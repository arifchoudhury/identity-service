import bcrypt
from app.auth.domain.interfaces.identity_provider import IdentityProvider
from app.auth.domain.entities.user import IdentityProviderUser

class LocalIdentityProvider(IdentityProvider):
    def __init__(self):
        self.users = {
            "admin@demo.com": {
                "id": "admin_123",
                "email": "admin@demo.com",
                "password_hash": bcrypt.hashpw(
                    "password123".encode(),
                    bcrypt.gensalt()
                ),
            },
            "user@demo.com": {
                "id": "user_456",
                "email": "user@demo.com",
                "password_hash": bcrypt.hashpw(
                    "password123".encode(),
                    bcrypt.gensalt()
                ),
            }
        }

    async def login_with_credentials(self, email: str, password: str) -> IdentityProviderUser | None:
        user = self.users.get(email)
        if not user:
            return None

        if not bcrypt.checkpw(password.encode(), user["password_hash"]):
            return None

        return IdentityProviderUser.create(user["id"], user["email"])

    async def get_sso_authorization_url(
        self,
        provider: str,
        redirect_uri: str,
    ) -> str:
        # Local provider does not support SSO
        return ""

    async def verify_sso(
        self,
        provider: str,
        access_token: str,
    ) -> IdentityProviderUser | None:
        # Local provider does not support SSO
        return None
