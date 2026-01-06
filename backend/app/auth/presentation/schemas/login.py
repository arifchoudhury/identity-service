from pydantic import BaseModel, EmailStr


class LoginCredentialRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: EmailStr
    role: str
    permissions: list[str] | None = None


class LoginResponse(BaseModel):
    success: bool
    message: str
    user: UserResponse | None
    access_token: str | None
    refresh_token: str | None
