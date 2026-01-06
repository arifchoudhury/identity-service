import hashlib
from google.cloud.firestore_v1.async_client import AsyncClient

from app.auth.domain.entities.refresh_token import RefreshToken
from app.auth.domain.interfaces.refresh_token_repository import RefreshTokenRepository

class FirestoreRefreshTokenRepository(RefreshTokenRepository):
    def __init__(self, client: AsyncClient, collection="refresh_tokens"):
        self.collection = client.collection(collection)

    async def create(self, token: RefreshToken) -> RefreshToken:
        ref = self.collection.document()
        await ref.set(token.model_dump(exclude={"id"}))
        return token.copy(update={"id": ref.id})

    async def get_valid(self, token_hash: str) -> RefreshToken | None:
        query = (
            self.collection
            .where("token_hash", "==", token_hash)
            .where("revoked", "==", False)
            .limit(1)
        )

        docs = [doc async for doc in query.stream()]
        if not docs:
            return None

        data = docs[0].to_dict()
        return RefreshToken(
            id=docs[0].id,
            user_id=data["user_id"],
            token_hash=data["token_hash"],
            expires_at=data["expires_at"],
            revoked=data.get("revoked", False),
        )

    async def revoke(self, token_id: str) -> None:
        await self.collection.document(token_id).update({"revoked": True})
