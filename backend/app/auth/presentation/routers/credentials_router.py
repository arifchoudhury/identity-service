from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth.application.models.login import LoginResult
from app.auth.application.models.refresh import RefreshResult
from app.auth.application.services.authentication_service import AuthenticationService
from app.auth.dependencies import get_authentication_service
from app.auth.presentation.schemas.login import (
    LoginCredentialRequest,
    LoginResponse,
    UserResponse,
)
from app.auth.presentation.schemas.logout import LogoutRequest, LogoutResponse
from app.auth.presentation.schemas.refresh import RefreshRequest, RefreshResponse

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
async def login(
    data: LoginCredentialRequest,
    service: Annotated[AuthenticationService, Depends(dependency=get_authentication_service)],
) -> LoginResponse:
    result: LoginResult = await service.login_with_credentials(data.email, data.password)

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


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    data: LogoutRequest,
    service: Annotated[AuthenticationService, Depends(get_authentication_service)],
) -> LogoutResponse:
    print(f"Logging out user with refresh token: {data.refresh_token}")
    await service.logout(data.refresh_token)

    return LogoutResponse(
        success=True,
        message="Logged out successfully",
    )


@router.post("/refresh")
async def refresh(
    data: RefreshRequest,
    service: Annotated[AuthenticationService, Depends(get_authentication_service)],
) -> RefreshResponse:
    # TODO: should we refresh the refresh token aswell as the access token?
    try:
        result: RefreshResult = await service.refresh(data.refresh_token)
        return RefreshResponse(
            access_token=result.access_token,
            expires_in=result.expires_in,
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        ) from None
