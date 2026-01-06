# app/auth/presentation/routers/sso_router.py

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth.application.services.authentication_service import AuthenticationService
from app.auth.dependencies import get_authentication_service
from app.auth.presentation.schemas.login import LoginResponse, UserResponse
from app.auth.presentation.schemas.sso import SSOExchangeRequest

router = APIRouter()


@router.get("/{provider}")
async def start_sso(
    provider: str,
    service: Annotated[AuthenticationService, Depends(get_authentication_service)],
):
    auth_url = await service.start_sso(provider)
    return {"auth_url": auth_url}


@router.post("/exchange", response_model=LoginResponse)
async def exchange_sso(
    data: SSOExchangeRequest,
    service: Annotated[AuthenticationService, Depends(get_authentication_service)],
):
    result = await service.login_sso(
        provider=data.provider,
        code=data.code,
    )

    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=result.message,
        )

    return LoginResponse(
        success=result.success,
        message=result.message,
        user=UserResponse(
            id=result.user.id,
            email=result.user.email,
            role=result.user.role,
            permissions=result.user.permissions,
        )
        if result.user
        else None,
        access_token=result.access_token,
        refresh_token=result.refresh_token,
    )
