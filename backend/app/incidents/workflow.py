"""Incident state machine from Phase 1 incident-design.md."""

from __future__ import annotations

INCIDENT_STATUSES = (
    "NEW",
    "ASSIGNED",
    "UNDER_INVESTIGATION",
    "CONFIRMED_THREAT",
    "FALSE_POSITIVE",
    "CONTAINED",
    "RESOLVED",
    "CLOSED",
)

ALLOWED_TRANSITIONS: dict[str, frozenset[str]] = {
    "NEW": frozenset({"ASSIGNED", "UNDER_INVESTIGATION"}),
    "ASSIGNED": frozenset({"UNDER_INVESTIGATION"}),
    "UNDER_INVESTIGATION": frozenset({"CONFIRMED_THREAT", "FALSE_POSITIVE"}),
    "CONFIRMED_THREAT": frozenset({"CONTAINED"}),
    "CONTAINED": frozenset({"RESOLVED"}),
    "FALSE_POSITIVE": frozenset({"CLOSED"}),
    "RESOLVED": frozenset({"CLOSED"}),
    "CLOSED": frozenset(),
}

RESPONSE_ACTION_TYPES = (
    "LOCK_ACCOUNT",
    "REVOKE_SESSIONS",
    "FORCE_PASSWORD_RESET",
    "BLOCK_IP",
    "RESTRICT_FILE_ACCESS",
    "ESCALATE_INCIDENT",
)

ACTION_STATUSES = ("RECOMMENDED", "APPROVED", "REJECTED", "SIMULATED", "EXECUTED")


def can_transition(current: str, nxt: str) -> bool:
    return nxt in ALLOWED_TRANSITIONS.get(current, frozenset())
