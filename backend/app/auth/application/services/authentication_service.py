from app.auth.domain.entities.user import IdentityProviderUser, User
from app.auth.domain.entities.refresh_token import RefreshToken
from datetime import datetime, timezone
import hashlib
from app.auth.application.models.refresh import RefreshResult
from app.auth.application.services.jwt_token_service import TokenService


from app.auth.domain.interfaces.identity_provider import IdentityProvider


from app.auth.domain.entities.user import (
    IdentityProviderUser,
    User,
)
from app.auth.domain.interfaces.identity_provider import IdentityProvider
from app.auth.domain.interfaces.user_repository import UserRepository
from app.auth.application.services.jwt_token_service import TokenService
from app.auth.application.models.login import LoginResult
from app.auth.domain.interfaces.refresh_token_repository import RefreshTokenRepository
from app.settings import settings


class AuthenticationService:
    def __init__(
        self,
        identity_provider: IdentityProvider,
        token_service: TokenService,
        user_repository: UserRepository,
        refresh_token_repository: RefreshTokenRepository,
    ):
        self.identity_provider: IdentityProvider = identity_provider
        self.token_service: TokenService = token_service
        self.user_repository: UserRepository = user_repository
        self.refresh_token_repository: RefreshTokenRepository = refresh_token_repository

    async def login_with_credentials(
        self,
        email: str,
        password: str,
    ) -> LoginResult:

        identity_user: IdentityProviderUser | None = await self.identity_provider.login_with_credentials(email, password)

        if not identity_user:
            return LoginResult(
                success=False,
                message="Invalid credentials",
                user=None,
                access_token=None,
            )

        # Look up internal user by external identity
        user: User | None = await self.user_repository.get_by_external_identity(
            provider=identity_user.provider,
            external_id=identity_user.id,
        )

        # Auto-provision user if not found
        if not user:
            user = await self.user_repository.create(
                User(
                    id=None,
                    email=identity_user.email,
                    provider=identity_user.provider,
                    external_id=identity_user.id,
                    role="default", 
                    permissions=[],
                )
            )

        access_token = self.token_service.issue_access_token(user)

        raw_refresh, refresh = self.token_service.issue_refresh_token(user.id)

        await self.refresh_token_repository.create(refresh)

        return LoginResult(
            success=True,
            message="Login successful",
            user=user,
            access_token=access_token,
            refresh_token=raw_refresh,
        )

    async def logout(self, raw_refresh_token: str) -> None:
        token_hash = hashlib.sha256(raw_refresh_token.encode()).hexdigest()

        refresh_token: RefreshToken | None = await self.refresh_token_repository.get_valid(token_hash)
        if not refresh_token:
            # already revoked or invalid → idempotent logout
            return

        await self.refresh_token_repository.revoke(refresh_token.id)

    async def refresh(self, raw_refresh_token: str) -> RefreshResult:
        token_hash = hashlib.sha256(raw_refresh_token.encode()).hexdigest()

        refresh_token: RefreshToken | None = await self.refresh_token_repository.get_valid(token_hash)
        if not refresh_token:
            raise ValueError("Invalid refresh token")

        if refresh_token.expires_at < datetime.now(tz=timezone.utc):
            raise ValueError("Expired refresh token")

        user: User | None = await self.user_repository.get_by_id(
            refresh_token.user_id
        )
        if not user:
            raise ValueError("User not found")

        access_token = self.token_service.issue_access_token(user)

        return RefreshResult(
            access_token=access_token,
            expires_in=settings.jwt_access_token_ttl,
        )

    async def start_sso(self, provider: str) -> str:
        return await self.identity_provider.get_sso_authorization_url(provider)

    async def login_sso(self, provider: str, code: str) -> LoginResult:
        identity_user: IdentityProviderUser | None = await self.identity_provider.verify_sso(
            provider=provider,
            code=code,
        )

        if not identity_user:
            return LoginResult(
                success=False,
                message="SSO authentication failed",
                user=None,
                access_token=None,
                refresh_token=None,
            )

        # Look up internal user by external identity
        user: User | None = await self.user_repository.get_by_external_identity(
            provider=identity_user.provider,
            external_id=identity_user.id,
        )

        # Auto-provision user if not found
        if not user:
            user = await self.user_repository.create(
                User(
                    id=None,
                    email=identity_user.email,
                    provider=identity_user.provider,
                    external_id=identity_user.id,
                    role="default",
                    permissions=[],
                )
            )

        access_token = self.token_service.issue_access_token(user)

        raw_refresh, refresh = self.token_service.issue_refresh_token(user.id)
        await self.refresh_token_repository.create(refresh)

        return LoginResult(
            success=True,
            message="Login successful",
            user=user,
            access_token=access_token,
            refresh_token=raw_refresh,
        )
        