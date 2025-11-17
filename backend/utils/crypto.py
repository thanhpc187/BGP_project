from __future__ import annotations

from typing import TYPE_CHECKING, Tuple

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

if TYPE_CHECKING:
    from backend.models.message import Message


def generate_keypair() -> Tuple[Ed25519PrivateKey, Ed25519PublicKey]:
    """Generate a new Ed25519 key pair."""
    private_key = Ed25519PrivateKey.generate()
    return private_key, private_key.public_key()


def sign_message(message: str | bytes, private_key: Ed25519PrivateKey) -> bytes:
    """Sign a message payload with the provided private key."""
    payload = message.encode("utf-8") if isinstance(message, str) else message
    return private_key.sign(payload)


def verify_signature(message: str | bytes, signature: bytes, public_key: Ed25519PublicKey) -> bool:
    """Verify a signature for a payload."""
    payload = message.encode("utf-8") if isinstance(message, str) else message
    try:
        public_key.verify(signature, payload)
        return True
    except InvalidSignature:
        return False


def create_signature_chain(message: "Message", general_id: int) -> str:
    """Create a human-readable signature chain string."""
    chain_preview = list(message.signature_chain or [])
    if not chain_preview or chain_preview[-1] != general_id:
        chain_preview.append(general_id)
    return "->".join(str(gid) for gid in chain_preview)
