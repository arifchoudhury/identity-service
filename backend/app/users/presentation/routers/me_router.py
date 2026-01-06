from typing import Annotated

from fastapi import APIRouter, Depends

from app.auth.domain.entities.user import User
from app.auth.presentation.dependencies.current_user import get_current_user

router = APIRouter()


@router.get("/me")
async def get_me(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user
