from app.auth.domain.interfaces.user_repository import UserRepository
from google.cloud.firestore_v1.async_client import AsyncClient
from app.auth.domain.entities.user import User

class FirestoreUserRepository(UserRepository):
    def __init__(
        self,
        client: AsyncClient,
        collection_name: str = "users",
    ):
        self.client = client
        self.collection = client.collection(collection_name)

    async def get_by_external_identity(
        self,
        provider: str,
        external_id: str,
    ) -> User | None:
        query = (
            self.collection
            .where("provider", "==", provider)
            .where("external_id", "==", external_id)
            .limit(1)
        )

        docs = [doc async for doc in query.stream()]

        if not docs:
            return None

        doc = docs[0]
        data = doc.to_dict()

        return User(
            id=doc.id,
            email=data["email"],
            provider=data["provider"],
            external_id=data["external_id"],
            role=data.get("role", ""),
            permissions=data.get("permissions", []),
        )

    async def create(self, user: User) -> User:
        doc_ref = self.collection.document()

        data = {
            "email": user.email,
            "provider": user.provider,
            "external_id": user.external_id,
            "role": user.role,
            "permissions": user.permissions,
        }

        await doc_ref.set(data)

        return User(
            id=doc_ref.id,
            email=user.email,
            provider=user.provider,
            external_id=user.external_id,
            role=user.role,
            permissions=user.permissions,
        )

    async def get_by_id(
        self,
        user_id: str,
    ) -> User | None:
        doc_ref = self.collection.document(user_id)
        doc = await doc_ref.get()

        if not doc.exists:
            return None

        data = doc.to_dict()

        return User(
            id=doc.id,
            email=data["email"],
            provider=data["provider"],
            external_id=data["external_id"],
            role=data.get("role", ""),
            permissions=data.get("permissions", []),
        )