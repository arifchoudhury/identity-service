from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.presentation.routers.credentials_router import router as credentials_router
from app.auth.presentation.routers.jwks_router import router as jwks_router
from app.auth.presentation.routers.sso_router import router as sso_router
from app.settings import settings
from app.users.presentation.routers.me_router import router as me_router


def create_app() -> FastAPI:
    app = FastAPI(title="Auth BFF")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(credentials_router, prefix="/auth", tags=["auth"])
    app.include_router(jwks_router, prefix="/auth", tags=["auth"])
    app.include_router(sso_router, prefix="/auth/sso", tags=["auth"])
    app.include_router(me_router, prefix="/users", tags=["users"])

    return app


app = create_app()
