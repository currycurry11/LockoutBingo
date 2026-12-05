"""File-backed persistence for game state."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import GameState


class GameStateRepository:
    def __init__(self, data_directory: Path, team_names: tuple[str, ...]):
        self.data_directory = data_directory
        self.state_path = data_directory / "game_state.json"
        self.scores_path = data_directory / "scores.json"
        self.team_names = team_names
        self.data_directory.mkdir(parents=True, exist_ok=True)

    def load(self) -> GameState:
        if not self.state_path.exists():
            state = GameState.empty(self.team_names)
            self.save(state)
            return state
        with self.state_path.open("r", encoding="utf-8") as file:
            return GameState.from_dict(json.load(file), self.team_names)

    def save(self, state: GameState) -> None:
        self._write_json(self.state_path, state.to_dict())
        self._write_json(self.scores_path, self.score_summary(state))

    def score_summary(self, state: GameState) -> dict[str, Any]:
        return {
            "teams": {
                name: {
                    "score": team.score,
                    "completed_tasks": sorted(team.completed_tasks),
                    "bingo_lines_awarded": sorted(team.bingo_lines_awarded),
                }
                for name, team in state.teams.items()
            }
        }

    @staticmethod
    def _write_json(path: Path, payload: dict[str, Any]) -> None:
        temporary_path = path.with_suffix(path.suffix + ".tmp")
        with temporary_path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2, ensure_ascii=False)
            file.write("\n")
        temporary_path.replace(path)

