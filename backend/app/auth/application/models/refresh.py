from pydantic import BaseModel


class RefreshResult(BaseModel):
    access_token: str
    expires_in: int
