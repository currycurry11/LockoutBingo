"""Domain models for Lockout Bingo."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Task:
    number: int
    name: str
    instructions: str
    judge_details: str = ""
    timer_mode: str | None = None
    timer_seconds: int | None = None
    location: str = "xxx"
    timer_increment: int | None = None


@dataclass
class Completion:
    task_number: int
    team_name: str
    submitted_by: int
    submitted_at: str
    placement: int
    points_awarded: int


@dataclass
class TeamState:
    name: str
    score: int = 0
    completed_tasks: list[int] = field(default_factory=list)
    bingo_lines_awarded: list[str] = field(default_factory=list)


@dataclass
class GameState:
    version: int = 1
    completions: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    teams: dict[str, TeamState] = field(default_factory=dict)
    registered_users: dict[str, str] = field(default_factory=dict)
    events: list[dict[str, Any]] = field(default_factory=list)

    @classmethod
    def empty(cls, team_names: tuple[str, ...]) -> "GameState":
        return cls(
            completions={},
            teams={name: TeamState(name=name) for name in team_names},
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: dict[str, Any], team_names: tuple[str, ...]) -> "GameState":
        state = cls(
            version=payload.get("version", 1),
            completions=payload.get("completions", {}),
            registered_users=payload.get("registered_users", {}),
            events=payload.get("events", []),
        )
        raw_teams = payload.get("teams", {})
        for name in team_names:
            raw = raw_teams.get(name, {})
            state.teams[name] = TeamState(
                name=name,
                score=int(raw.get("score", 0)),
                completed_tasks=list(raw.get("completed_tasks", [])),
                bingo_lines_awarded=list(raw.get("bingo_lines_awarded", [])),
            )
        return state

