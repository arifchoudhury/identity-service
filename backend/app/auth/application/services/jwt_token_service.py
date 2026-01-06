import hashlib
import secrets
import jwt
from datetime import datetime, timedelta, timezone

from app.auth.domain.entities.user import User
from app.auth.security.key_store import KeyStore
from app.auth.domain.entities.refresh_token import RefreshToken
from app.settings import settings

class TokenService:
    def __init__(self, key_store: KeyStore):
        self.key_store: KeyStore = key_store

    def issue_access_token(self, user: User) -> str:
        now = datetime.now(tz=timezone.utc)

        payload = {
            "sub": user.id,
            "email": user.email,
            "iss": settings.jwt_issuer,
            "aud": settings.jwt_audience,
            "iat": now,
            "exp": now + timedelta(seconds=settings.jwt_access_token_ttl),
        }

        private_key, kid = self.key_store.active_key()

        return jwt.encode(
            payload,
            private_key,
            algorithm="RS256",
            headers={"kid": kid}
        )

    def issue_refresh_token(self, user_id: str) -> tuple[str, RefreshToken]:
        raw = secrets.token_urlsafe(64)
        hashed = hashlib.sha256(raw.encode()).hexdigest()

        refresh = RefreshToken(
            id=None,
            user_id=user_id,
            token_hash=hashed,
            expires_at=datetime.now(tz=timezone.utc) + timedelta(seconds=settings.jwt_refresh_token_ttl),
        )

        return raw, refresh