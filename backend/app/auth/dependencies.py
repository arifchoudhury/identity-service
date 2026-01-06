from google.cloud.firestore_v1.async_client import AsyncClient

from app.auth.application.services.jwt_token_service import TokenService
from app.auth.application.services.authentication_service import AuthenticationService
from app.auth.infrastructure.identity_providers.local_identity_provider import LocalIdentityProvider
# from app.auth.infrastructure.identity_providers.supabase_identity_provider import SupabaseIdentityProvider
from app.auth.infrastructure.identity_providers.gcip_identity_provider import GCIPIdentityProvider
from app.auth.infrastructure.repositories.firestore_user_repository import FirestoreUserRepository
from app.auth.security.key_store import KeyStore
from app.settings import settings
from app.auth.infrastructure.repositories.firestore_refresh_token_repository import FirestoreRefreshTokenRepository

# Application-scoped singletons (created once)
key_store: KeyStore = KeyStore(
    pem=settings.jwt_private_key,
    kid=settings.jwt_key_id,
)
token_service: TokenService = TokenService(key_store=key_store)
firestore_client: AsyncClient = AsyncClient(
    project=settings.gcip_project_id,
)

def get_identity_provider() -> LocalIdentityProvider  | GCIPIdentityProvider:

    selected_auth_provider = settings.auth_provider.lower()

    if selected_auth_provider == "gcip":
        return GCIPIdentityProvider(
            api_key=settings.gcip_api_key,
            project_id=settings.gcip_project_id,
        )
    elif selected_auth_provider == "local":
        return LocalIdentityProvider()
    # elif selected_auth_provider == "supabase":
    #     return SupabaseIdentityProvider(
    #         url=settings.supabase_url,
    #         anon_key=settings.supabase_anon_key,
    #     )
    else:
        raise ValueError(f"Unsupported auth provider: {settings.auth_provider}")

def get_user_repository() -> FirestoreUserRepository:
    return FirestoreUserRepository(
        client=firestore_client,
        collection_name="users",
    )

def get_refresh_token_repository() -> FirestoreRefreshTokenRepository:
    return FirestoreRefreshTokenRepository(
        client=firestore_client,
        collection="refresh_tokens"
    )

def get_authentication_service() -> AuthenticationService:
    return AuthenticationService(
        identity_provider=get_identity_provider(),
        token_service=token_service,
        user_repository=get_user_repository(),
        refresh_token_repository=get_refresh_token_repository(),
    )