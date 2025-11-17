from __future__ import annotations

import random
from collections import Counter
from typing import Dict, Iterable, List, Optional, Sequence, Set

from .message import Message
from backend.utils.crypto import generate_keypair, sign_message, verify_signature


class General:
    """Represents a commander or lieutenant participating in the simulation."""

    SAFE_DEFAULT = "RETREAT"

    def __init__(self, general_id: int, is_traitor: bool = False, is_commander: bool = False) -> None:
        self.id = general_id
        self.is_traitor = is_traitor
        self.is_commander = is_commander
        self.received_messages: List[Message] = []
        self.decision: Optional[str] = None
        self.signature_chain: List[int] = []
        self._private_key, self.public_key = generate_keypair()
        self.known_public_keys: Dict[int, object] = {}
        self.observed_signature_payloads: Set[str] = set()
        self._random = random.Random(self.id)

    def set_known_public_keys(self, mapping: Dict[int, object]) -> None:
        self.known_public_keys = mapping

    def clear_messages(self) -> None:
        self.received_messages.clear()
        self.signature_chain.clear()
        self.decision = None
        self.observed_signature_payloads.clear()

    def send_message(self, value: str, recipients: Iterable[int], signed: bool = False) -> List[Message]:
        """Send a message to the provided recipients."""
        outbound: List[Message] = []
        for recipient in recipients:
            msg_value, is_corrupted = self._maybe_corrupt_value(value)
            message = Message(sender_id=self.id, value=msg_value, recipients=[recipient])
            if is_corrupted:
                message.corrupt(msg_value)
            if signed:
                payload = message.compose_payload(self.id)
                signature = sign_message(payload, self._private_key)
                message.add_signature(self.id, signature, payload)
                self.observed_signature_payloads.add(payload)
            outbound.append(message)
        return outbound

    def receive_message(self, message: Message) -> None:
        """Store message for future decision making."""
        self.received_messages.append(message)
        for signature in message.signatures:
            self.observed_signature_payloads.add(signature["payload"])

    def relay_message(self, message: Message, other_generals: Sequence[int], signed: bool = False) -> List[Message]:
        """Relay a previously received message to other generals."""
        outbound: List[Message] = []
        for recipient_id in other_generals:
            clone = message.clone_for_recipient(new_sender_id=self.id, recipient_id=recipient_id)
            if signed:
                if self.id in (clone.signature_chain or []):
                    continue
                payload = clone.compose_payload(self.id)
                signature = sign_message(payload, self._private_key)
                clone.add_signature(self.id, signature, payload)
                self.observed_signature_payloads.add(payload)
            else:
                new_value, is_corrupted = self._maybe_corrupt_value(clone.value)
                if is_corrupted:
                    clone.corrupt(new_value)
            outbound.append(clone)
        return outbound

    def compute_majority_vote(self, messages: Optional[List[Message]] = None) -> str:
        """Compute majority vote from received messages."""
        relevant_messages = messages if messages is not None else self.received_messages
        values = [msg.value for msg in relevant_messages]
        if not values:
            self.decision = self.SAFE_DEFAULT
            return self.decision
        counts = Counter(values)
        majority, votes = counts.most_common(1)[0]
        if votes > len(values) / 2:
            self.decision = majority
        else:
            self.decision = self.SAFE_DEFAULT
        return self.decision

    def verify_signature_chain(self, message: Message) -> bool:
        """Verify all signatures attached to a message."""
        if not message.signatures:
            return False
        for signature in message.signatures:
            general_id = signature["general_id"]
            public_key = self.known_public_keys.get(general_id)
            if public_key is None:
                return False
            signature_bytes = bytes.fromhex(signature["signature"])
            payload = signature["payload"]
            if not verify_signature(payload, signature_bytes, public_key):
                return False
        return True

    def set_decision(self, decision: str) -> None:
        self.decision = decision

    def _maybe_corrupt_value(self, value: str) -> tuple[str, bool]:
        if not self.is_traitor:
            return value, False
        corrupt_value = self._random.choice([value, "ATTACK", "RETREAT"])
        is_corrupted = corrupt_value != value
        return corrupt_value, is_corrupted
