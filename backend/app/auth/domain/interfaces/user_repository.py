from abc import ABC, abstractmethod
from app.auth.domain.entities.user import User

class UserRepository(ABC):
    @abstractmethod
    async def get_by_external_identity(
        self,
        provider: str,
        external_id: str,
    ) -> User | None:
        ...

    @abstractmethod
    async def create(
        self,
        user: User,
    ) -> User:
        ...

    @abstractmethod
    async def get_by_id(
        self,
        user_id: str,
    ) -> User | None:
        ...