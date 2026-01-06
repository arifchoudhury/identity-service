from abc import ABC, abstractmethod

from app.auth.domain.entities.user import IdentityProviderUser


class IdentityProvider(ABC):
    @abstractmethod
    async def login_with_credentials(
        self, email: str, password: str
    ) -> IdentityProviderUser | None:
        """Authenticate user and return domain User"""
        pass

    @abstractmethod
    async def get_sso_authorization_url(
        self,
        provider: str,
    ) -> str: ...

    @abstractmethod
    async def verify_sso(
        self,
        provider: str,
        code: str,
    ) -> IdentityProviderUser | None: ...
