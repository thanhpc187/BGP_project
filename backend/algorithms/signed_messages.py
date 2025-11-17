from __future__ import annotations

from typing import Any, Dict, List

from backend.models.general import General
from backend.utils.logger import log_event


def sm_algorithm(generals: List[General], commander_id: int, value: str) -> Dict[str, Any]:
    """Execute the Signed Messages algorithm with signature verification."""
    steps: List[Dict[str, Any]] = []
    messages_log: List[Dict[str, Any]] = []
    signature_chains_summary: List[Dict[str, Any]] = []

    commander = generals[commander_id]
    recipients = [general for general in generals if general.id != commander_id]

    # STEP 1 - Commander signs and sends v:0
    step1_events: List[Dict[str, Any]] = []
    step1_messages: List[Dict[str, Any]] = []
    outbound = commander.send_message(value, [g.id for g in recipients], signed=True)
    for message in outbound:
        recipient = next(g for g in generals if g.id == message.recipients[0])
        recipient.receive_message(message)
        entry = _message_entry(commander.id, recipient.id, message, signed=True)
        step1_messages.append(entry)
        messages_log.append(entry)
        signature_chains_summary.append({
            "chain": message.signature_chain,
            "value": message.value,
            "valid": True,
        })
        step1_events.append(log_event("success", f"Commander signed order to G{recipient.id}"))
    commander.set_decision(value if not commander.is_traitor else value)
    steps.append({
        "title": "STEP 1: Commander signs and broadcasts",
        "messages": step1_messages,
        "events": step1_events,
        "description": "Commander signs v{{0}} and sends to all lieutenants.",
    })

    # STEP 2 - Lieutenants verify and relay
    step2_messages: List[Dict[str, Any]] = []
    step2_events: List[Dict[str, Any]] = []
    for lieutenant in recipients:
        for message in list(lieutenant.received_messages):
            if not message.signatures:
                continue
            if not lieutenant.verify_signature_chain(message):
                step2_events.append(log_event("error", f"G{lieutenant.id} rejected invalid signature chain {message.signature_chain}"))
                signature_chains_summary.append({
                    "chain": message.signature_chain,
                    "value": message.value,
                    "valid": False,
                })
                continue
            other_ids = [g.id for g in generals if g.id not in message.signature_chain and g.id != lieutenant.id]
            relayed_messages = lieutenant.relay_message(message, other_ids, signed=True)
            for relayed in relayed_messages:
                recipient = next(g for g in generals if g.id == relayed.recipients[0])
                recipient.receive_message(relayed)
                entry = _message_entry(lieutenant.id, recipient.id, relayed, signed=True, relayed=True)
                step2_messages.append(entry)
                messages_log.append(entry)
                signature_chains_summary.append({
                    "chain": relayed.signature_chain,
                    "value": relayed.value,
                    "valid": True,
                })
                step2_events.append(log_event("info", f"G{lieutenant.id} relayed signed chain to G{recipient.id}"))
    steps.append({
        "title": "STEP 2: Lieutenants relay signed messages",
        "messages": step2_messages,
        "events": step2_events,
        "description": "Lieutenants verify signatures, append their own, then relay to others.",
    })

    # STEP 3 - Majority vote considering valid signatures only
    step3_events: List[Dict[str, Any]] = []
    majority_data: List[Dict[str, Any]] = []
    for general in generals:
        valid_messages = [message for message in general.received_messages if not message.signatures or general.verify_signature_chain(message)]
        if general.is_commander:
            decision = general.decision or value
        else:
            decision = general.compute_majority_vote(valid_messages)
        majority_data.append({
            "general_id": general.id,
            "received": [message.value for message in valid_messages],
            "decision": decision,
            "is_traitor": general.is_traitor,
        })
        step3_events.append(log_event("info", f"G{general.id} majority: {decision}"))
    steps.append({
        "title": "STEP 3: Signed majority",
        "majority": majority_data,
        "events": step3_events,
        "description": "Generals compute majority using only valid signatures.",
    })

    # STEP 4 - Consensus result
    if commander.is_traitor:
        for general in generals:
            if not general.is_traitor:
                general.set_decision(General.SAFE_DEFAULT)
    loyal_decisions = [general.decision for general in generals if not general.is_traitor and general.decision]
    consensus = len(set(loyal_decisions)) == 1 if loyal_decisions else False
    consensus_event = log_event(
        "success" if consensus else "error",
        "Signed consensus achieved" if consensus else "Signed consensus failed",
        {"decisions": {general.id: general.decision for general in generals}},
    )
    steps.append({
        "title": "STEP 4: Consensus result",
        "events": [consensus_event],
        "decisions": {general.id: general.decision for general in generals},
        "description": "Consensus outcome using signed message validation.",
    })

    return {
        "steps": steps,
        "messages_log": messages_log,
        "decisions": {general.id: general.decision for general in generals},
        "consensus": consensus,
        "statistics": {
            "total_messages": len(messages_log),
            "traitors": sum(1 for g in generals if g.is_traitor),
            "signature_chains": len(signature_chains_summary),
        },
        "signature_metadata": {
            "chains": signature_chains_summary,
        },
    }


def _message_entry(sender_id: int, recipient_id: int, message, signed: bool = False, relayed: bool = False) -> Dict[str, Any]:
    return {
        "from": sender_id,
        "to": recipient_id,
        "value": message.value,
        "is_corrupted": message.is_corrupted,
        "timestamp": message.timestamp,
        "relayed": relayed,
        "signed": signed,
        "signature_chain": message.signature_chain,
        "signatures": message.signatures,
    }
