from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Message:
    """Represents a single transmission between generals."""

    sender_id: int
    value: str
    recipients: List[int]
    origin_id: Optional[int] = None
    signature_chain: Optional[List[int]] = None
    timestamp: float = field(default_factory=time.time)
    is_corrupted: bool = False
    signatures: List[Dict[str, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.origin_id is None:
            self.origin_id = self.sender_id
        if not self.signature_chain:
            self.signature_chain = [self.sender_id]

    def add_signature(self, general_id: int, signature: bytes, payload: str) -> None:
        """Attach a signature to the message for SM algorithm."""
        sig_hex = signature.hex() if isinstance(signature, (bytes, bytearray)) else signature
        self.signatures.append({
            "general_id": general_id,
            "signature": sig_hex,
            "payload": payload,
        })
        if self.signature_chain and self.signature_chain[-1] != general_id:
            self.signature_chain.append(general_id)

    def get_signature_string(self) -> str:
        """Return a readable representation of the signature chain."""
        chain = "->".join(str(gid) for gid in self.signature_chain or [])
        return f"v{{{self.value}}}|origin:{self.origin_id}|chain:{chain}"

    def compose_payload(self, signer_id: int) -> str:
        """Create the canonical payload string a signer must sign."""
        chain_preview = list(self.signature_chain or [])
        if not chain_preview or chain_preview[-1] != signer_id:
            chain_preview.append(signer_id)
        chain = "->".join(str(gid) for gid in chain_preview)
        return f"origin={self.origin_id};value={self.value};chain={chain}"

    def corrupt(self, new_value: Optional[str] = None) -> None:
        """Mark message as corrupted and optionally override its value."""
        if new_value is not None:
            self.value = new_value
        self.is_corrupted = True

    def clone_for_recipient(self, new_sender_id: int, recipient_id: int) -> "Message":
        """Create a shallow copy tailored for a single recipient."""
        return Message(
            sender_id=new_sender_id,
            value=self.value,
            recipients=[recipient_id],
            origin_id=self.origin_id,
            signature_chain=list(self.signature_chain or []),
            timestamp=self.timestamp,
            is_corrupted=self.is_corrupted,
            signatures=list(self.signatures),
        )

    def to_transport_dict(self) -> Dict[str, Any]:
        """Serialize message for API responses."""
        return {
            "sender": self.sender_id,
            "origin": self.origin_id,
            "recipients": self.recipients,
            "value": self.value,
            "timestamp": self.timestamp,
            "is_corrupted": self.is_corrupted,
            "signature_chain": list(self.signature_chain or []),
            "signatures": list(self.signatures),
        }
