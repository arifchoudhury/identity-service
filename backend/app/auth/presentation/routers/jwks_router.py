from fastapi import APIRouter

from app.auth.dependencies import key_store

router = APIRouter()


@router.get("/.well-known/jwks.json")
def jwks():
    return key_store.jwks()
