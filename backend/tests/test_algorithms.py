from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from backend.algorithms.oral_messages import om_algorithm
from backend.algorithms.signed_messages import sm_algorithm
from backend.models.general import General


def _build_generals(num_generals: int, traitor_ids: set[int], commander_id: int = 0) -> list[General]:
    generals = [General(i, is_traitor=(i in traitor_ids), is_commander=(i == commander_id)) for i in range(num_generals)]
    public = {g.id: g.public_key for g in generals}
    for general in generals:
        general.set_known_public_keys(public)
    return generals


def test_om_consensus_with_single_traitor() -> None:
    generals = _build_generals(4, {2})
    result = om_algorithm(generals, commander_id=0, value="ATTACK", m=1)
    loyal_decisions = [decision for gid, decision in result["decisions"].items() if gid != 2]
    assert all(decision == "ATTACK" for decision in loyal_decisions)
    assert result["consensus"] is True


def test_om_traitor_commander_defaults_retreat() -> None:
    generals = _build_generals(4, {0})
    result = om_algorithm(generals, commander_id=0, value="ATTACK", m=1)
    loyal_decisions = [decision for gid, decision in result["decisions"].items() if gid != 0]
    assert all(decision == "RETREAT" for decision in loyal_decisions)
    assert result["consensus"] is True


def test_sm_detects_signature_mismatch() -> None:
    generals = _build_generals(7, {2, 5})
    result = sm_algorithm(generals, commander_id=0, value="ATTACK")
    assert result["consensus"] is True
    assert result["signature_metadata"]["chains"]


def test_sm_no_traitors_reaches_perfect_consensus() -> None:
    generals = _build_generals(3, set())
    result = sm_algorithm(generals, commander_id=0, value="ATTACK")
    assert all(decision == "ATTACK" for decision in result["decisions"].values())
    assert result["consensus"] is True
