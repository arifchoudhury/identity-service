from pydantic import BaseModel


class SSOExchangeRequest(BaseModel):
    provider: str
    code: str
