from pydantic import BaseModel
from app.auth.domain.entities.user import User

class LoginResult(BaseModel):
    success: bool
    message: str
    user: User | None
    access_token: str | None
    refresh_token: str | None = None

    model_config = {
        "frozen": True
    }
