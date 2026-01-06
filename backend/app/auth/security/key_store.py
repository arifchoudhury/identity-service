import base64

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


class KeyStore:
    def __init__(self, pem: str, kid: str):
        # Check if the PEM is base64-encoded and decode if necessary
        if not pem.startswith("-----BEGIN"):
            try:
                # Decode base64-encoded PEM
                pem = base64.b64decode(pem).decode("utf-8")
            except Exception as e:
                raise ValueError(f"Invalid PEM format: not valid base64 or PEM: {e}") from None

        self._private_key = serialization.load_pem_private_key(
            pem.encode(),
            password=None,
        )
        self._kid = kid

        if not isinstance(self._private_key, rsa.RSAPrivateKey):
            raise ValueError("Only RSA private keys are supported")

    def active_key(self):
        """
        Returns the active private key and its key id (kid)
        Used for signing JWTs.
        """
        return self._private_key, self._kid

    def jwks(self) -> dict:
        """
        Returns a JSON Web Key Set (JWKS) derived from the public key.
        Used by downstream services to verify JWT signatures.
        """
        public_numbers = self._private_key.public_key().public_numbers()

        n = (
            base64.urlsafe_b64encode(
                public_numbers.n.to_bytes(
                    (public_numbers.n.bit_length() + 7) // 8,
                    "big",
                )
            )
            .rstrip(b"=")
            .decode("utf-8")
        )

        e = (
            base64.urlsafe_b64encode(
                public_numbers.e.to_bytes(
                    (public_numbers.e.bit_length() + 7) // 8,
                    "big",
                )
            )
            .rstrip(b"=")
            .decode("utf-8")
        )

        return {
            "keys": [
                {
                    "kty": "RSA",
                    "use": "sig",
                    "alg": "RS256",
                    "kid": self._kid,
                    "n": n,
                    "e": e,
                }
            ]
        }

    def public_key_pem(self) -> str:
        public_key = self._private_key.public_key()
        return public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("utf-8")
