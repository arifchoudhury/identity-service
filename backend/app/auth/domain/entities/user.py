from pydantic import BaseModel, EmailStr


class IdentityProviderUser(BaseModel):
    id: str
    email: EmailStr
    provider: str  # google | microsoft | email

    @classmethod
    def create(cls, user_id: str, email: str, provider: str) -> "IdentityProviderUser":
        return cls(id=user_id, email=email, provider=provider)


class User(BaseModel):
    id: str | None
    email: EmailStr
    provider: str
    external_id: str
    role: str
    permissions: list[str] = []
