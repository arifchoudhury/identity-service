from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    env: str = "local"

    cors_allowed_origins: list[str] = Field(default_factory=list)

    # JWT
    jwt_private_key: str
    jwt_key_id: str = "auth-bff-key-1"
    jwt_issuer: str = "auth.yourapp.com"
    jwt_audience: str = "api.yourapp.com"
    jwt_access_token_ttl: int = 900  # in seconds
    jwt_refresh_token_ttl: int = 2592000  # in seconds (30 days)

    auth_provider: str = "local"  # Options: local, gcip

    # GCIP (Identity Platform)
    gcip_project_id: str
    gcip_api_key: str
    # SSO OAuth
    gcip_oauth_client_id: str
    gcip_oauth_client_secret: str
    sso_redirect_uri: str

    class Config:
        env_file = ".env"
        env_prefix = ""


settings = Settings()
