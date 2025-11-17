from __future__ import annotations

import random
from typing import Any, Dict, List, Optional

from backend.algorithms.oral_messages import om_algorithm
from backend.algorithms.signed_messages import sm_algorithm
from backend.models.general import General
from backend.utils.logger import log_event


class ByzantineSimulation:
    """Manages the state machine for both OM and SM simulations."""

    def __init__(self, num_generals: int, num_traitors: int, algorithm: str = "OM", commander_id: int = 0, command_value: str = "ATTACK") -> None:
        self.num_generals = num_generals
        self.num_traitors = num_traitors
        self.algorithm = algorithm.upper()
        self.commander_id = commander_id
        self.command_value = command_value
        self.generals: List[General] = []
        self.messages_log: List[Dict[str, Any]] = []
        self.step_history: List[Dict[str, Any]] = []
        self.messages_per_step: List[int] = []
        self.current_step = 0
        self.max_steps = 0
        self.consensus_reached = False
        self.final_decisions: Dict[int, str] = {}
        self.statistics: Dict[str, Any] = {}
        self.signature_metadata: Dict[str, Any] = {}
        self._rng = random.Random()
        self.initialize_generals()

    def initialize_generals(self) -> None:
        """Create generals and assign traitors/commanders."""
        self.generals = [General(general_id=i, is_commander=(i == self.commander_id)) for i in range(self.num_generals)]
        self.set_traitors(self.num_traitors)
        public_keys = {general.id: general.public_key for general in self.generals}
        for general in self.generals:
            general.set_known_public_keys(public_keys)
            general.clear_messages()
        self._prepare_algorithm_state()

    def set_traitors(self, num_traitors: int) -> None:
        """Randomly mark a subset of generals as traitors."""
        all_ids = list(range(self.num_generals))
        traitor_ids = set(self._rng.sample(all_ids, k=num_traitors))
        for general in self.generals:
            general.is_traitor = general.id in traitor_ids
            general.is_commander = general.id == self.commander_id

    def _prepare_algorithm_state(self) -> None:
        """Run the selected algorithm to pre-compute step history."""
        if self.algorithm == "SM":
            result = sm_algorithm(self.generals, self.commander_id, self.command_value)
        else:
            result = om_algorithm(self.generals, self.commander_id, self.command_value, self.num_traitors)
        self.step_history = result["steps"]
        self.messages_log = result["messages_log"]
        self.final_decisions = result["decisions"]
        self.consensus_reached = result["consensus"]
        self.statistics = result.get("statistics", {})
        self.signature_metadata = result.get("signature_metadata", {})
        self.max_steps = len(self.step_history)
        self.messages_per_step = [len(step.get("messages", [])) for step in self.step_history]
        self.current_step = 0

    def run_step(self) -> Dict[str, Any]:
        """Return the next step snapshot."""
        if self.current_step >= self.max_steps:
            final_events = [log_event("info", "Simulation already completed.")]
            return {
                "step_number": self.current_step,
                "step_payload": {"events": final_events, "title": "Simulation complete"},
                "state": self.get_current_state(),
                "progress": self._progress_value(),
            }
        step_payload = self.step_history[self.current_step]
        self.current_step += 1
        payload = {
            "step_number": self.current_step,
            "step_payload": step_payload,
            "state": self.get_current_state(),
            "progress": self._progress_value(),
        }
        return payload

    def run_all(self) -> Dict[str, Any]:
        """Return the full simulation outcome."""
        self.current_step = self.max_steps
        return {
            "total_steps": self.max_steps,
            "messages_log": self.messages_log,
            "decisions": self.final_decisions,
            "consensus": self.consensus_reached,
            "state": self.get_current_state(),
            "progress": 1.0,
        }

    def get_current_state(self) -> Dict[str, Any]:
        """Expose serializable state for the frontend."""
        decision_ready_step = max(self.max_steps - 1, 0)
        decisions_payload = self.final_decisions if self.current_step >= decision_ready_step else {}
        generals_state = []
        for general in self.generals:
            visible_messages = (
                [msg.to_transport_dict() for msg in general.received_messages]
                if self.current_step >= decision_ready_step
                else []
            )
            generals_state.append(
                {
                    "id": general.id,
                    "is_traitor": general.is_traitor,
                    "is_commander": general.is_commander,
                    "decision": general.decision if self.current_step >= decision_ready_step else None,
                    "messages": visible_messages,
                }
            )
        messages_sent = sum(self.messages_per_step[: self.current_step])
        return {
            "generals": generals_state,
            "current_step": self.current_step,
            "max_steps": self.max_steps,
            "messages_sent": messages_sent,
            "consensus": self.consensus_reached if self.current_step >= self.max_steps else False,
            "decisions": decisions_payload,
            "statistics": self.statistics,
            "signature_metadata": self.signature_metadata,
        }

    def reset(self) -> None:
        """Reset the simulation with the existing configuration."""
        self.initialize_generals()

    def validate_consensus(self) -> bool:
        """Validate consensus among loyal generals."""
        loyal_decisions = {general.decision for general in self.generals if not general.is_traitor and general.decision}
        return len(loyal_decisions) == 1

    def _progress_value(self) -> float:
        return 0.0 if self.max_steps == 0 else self.current_step / self.max_steps
