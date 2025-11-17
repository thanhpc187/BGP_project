from __future__ import annotations

from typing import Any, Dict, List

from backend.models.general import General
from backend.utils.logger import log_event


def om_algorithm(generals: List[General], commander_id: int, value: str, m: int) -> Dict[str, Any]:
    """Execute the Oral Messages OM(m) algorithm step-by-step."""
    steps: List[Dict[str, Any]] = []
    messages_log: List[Dict[str, Any]] = []
    commander = generals[commander_id]
    recipients = [general for general in generals if general.id != commander_id]

    # STEP 1
    step1_messages: List[Dict[str, Any]] = []
    step1_events: List[Dict[str, Any]] = []
    outbound = commander.send_message(value, [g.id for g in recipients], signed=False)
    for message in outbound:
        recipient = next(g for g in generals if g.id == message.recipients[0])
        recipient.receive_message(message)
        entry = _message_entry(commander.id, recipient.id, message)
        step1_messages.append(entry)
        messages_log.append(entry)
        event = log_event("success" if not message.is_corrupted else "warning", f"Commander → G{recipient.id}: {message.value}")
        step1_events.append(event)
    commander.set_decision(value if not commander.is_traitor else value)
    steps.append({
        "title": "STEP 1: Commander sends order",
        "messages": step1_messages,
        "events": step1_events,
        "description": "The commander broadcasts the initial order to all lieutenants.",
    })

    # STEP 2
    step2_messages: List[Dict[str, Any]] = []
    step2_events: List[Dict[str, Any]] = []
    for lieutenant in recipients:
        other_ids = [g.id for g in generals if g.id not in (commander_id, lieutenant.id)]
        base_value = lieutenant.received_messages[-1].value if lieutenant.received_messages else value
        relayed_messages = lieutenant.send_message(base_value, other_ids, signed=False)
        for relayed in relayed_messages:
            recipient = next(g for g in generals if g.id == relayed.recipients[0])
            recipient.receive_message(relayed)
            entry = _message_entry(lieutenant.id, recipient.id, relayed, relayed=True)
            step2_messages.append(entry)
            messages_log.append(entry)
            event = log_event("info" if not relayed.is_corrupted else "warning", f"G{lieutenant.id} → G{recipient.id}: {relayed.value}")
            step2_events.append(event)
    steps.append({
        "title": "STEP 2: Lieutenants relay messages",
        "messages": step2_messages,
        "events": step2_events,
        "description": "Each lieutenant forwards the order to every other lieutenant.",
    })

    # STEP 3
    majority_data: List[Dict[str, Any]] = []
    step3_events: List[Dict[str, Any]] = []
    for general in generals:
        if general.is_commander:
            decision = general.decision or value
        else:
            decision = general.compute_majority_vote()
        received_values = [message.value for message in general.received_messages]
        majority_data.append({
            "general_id": general.id,
            "received": received_values,
            "decision": decision,
            "is_traitor": general.is_traitor,
        })
        step3_events.append(log_event("info", f"G{general.id} majority: {decision}"))
    steps.append({
        "title": "STEP 3: Majority vote",
        "majority": majority_data,
        "events": step3_events,
        "description": "Generals compute a majority vote based on received orders.",
    })

    # STEP 4
    if commander.is_traitor:
        for general in generals:
            if not general.is_traitor:
                general.set_decision(General.SAFE_DEFAULT)
    loyal_decisions = [general.decision for general in generals if not general.is_traitor and general.decision]
    consensus = len(set(loyal_decisions)) == 1 if loyal_decisions else False
    consensus_event = log_event(
        "success" if consensus else "error",
        "Consensus reached" if consensus else "Consensus failed",
        {"decisions": {general.id: general.decision for general in generals}},
    )
    steps.append({
        "title": "STEP 4: Consensus result",
        "events": [consensus_event],
        "decisions": {general.id: general.decision for general in generals},
        "description": "Final consensus status displayed for all generals.",
    })

    return {
        "steps": steps,
        "messages_log": messages_log,
        "decisions": {general.id: general.decision for general in generals},
        "consensus": consensus,
        "statistics": {
            "total_messages": len(messages_log),
            "tolerance_m": m,
            "traitors": sum(1 for g in generals if g.is_traitor),
        },
    }


def _message_entry(sender_id: int, recipient_id: int, message, relayed: bool = False) -> Dict[str, Any]:
    return {
        "from": sender_id,
        "to": recipient_id,
        "value": message.value,
        "is_corrupted": message.is_corrupted,
        "timestamp": message.timestamp,
        "relayed": relayed,
        "signature_chain": message.signature_chain,
    }
