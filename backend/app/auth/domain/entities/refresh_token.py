from datetime import datetime

from pydantic import BaseModel


class RefreshToken(BaseModel):
    id: str | None
    user_id: str
    token_hash: str
    expires_at: datetime
    revoked: bool = False
