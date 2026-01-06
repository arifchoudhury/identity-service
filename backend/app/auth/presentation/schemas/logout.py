from pydantic import BaseModel


class LogoutResponse(BaseModel):
    success: bool
    message: str


class LogoutRequest(BaseModel):
    refresh_token: str
