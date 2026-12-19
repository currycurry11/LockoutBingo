"""Lockout Bingo rules and application service."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .config import (
    BINGO_BONUS_POINTS,
    FIRST_PLACE_POINTS,
    GAME_ACTIVE,
    MAX_SCORING_PLACES,
    POSE_PLACEMENT_POINTS,
    POSE_TASK_NUMBER,
    SECOND_PLACE_POINTS,
    TEAM_NAMES,
    TASKS,
    BOARD_LAYOUT,
)
from .models import Completion, GameState, Task, utc_now_iso
from .repository import GameStateRepository


@dataclass(frozen=True)
class CompletionResult:
    accepted: bool
    message: str
    placement: int | None = None
    points_awarded: int = 0
    new_bingo_lines: tuple[str, ...] = ()


class BingoCalculator:
    """Calculates bingo lines from the tasks that earned points."""

    def __init__(self, board_size: int = 5):
        self.board_size = board_size

    def completed_lines(self, completed_tasks: Iterable[int]) -> set[str]:
        completed = set(completed_tasks)
        lines: set[str] = set()
        for row in range(self.board_size):
            cells = {row * self.board_size + column + 1 for column in range(self.board_size)}
            if cells <= completed:
                lines.add(f"row-{row + 1}")
        for column in range(self.board_size):
            cells = {row * self.board_size + column + 1 for row in range(self.board_size)}
            if cells <= completed:
                lines.add(f"column-{column + 1}")
        main_diagonal = {i * self.board_size + i + 1 for i in range(self.board_size)}
        other_diagonal = {i * self.board_size + (self.board_size - i) for i in range(self.board_size)}
        if main_diagonal <= completed:
            lines.add("diagonal-main")
        if other_diagonal <= completed:
            lines.add("diagonal-other")
        return lines


class LockoutBingoService:
    def __init__(self, repository: GameStateRepository):
        self.repository = repository
        self.tasks = {task.number: Task(task.number, task.name, task.instructions, task.judge_details, task.timer_mode, task.timer_seconds, task.location, task.timer_increment) for task in TASKS}
        self.team_names = TEAM_NAMES
        self.bingo = BingoCalculator()

    def register_user(self, user_id: int, team_name: str) -> None:
        state = self.repository.load()
        state.registered_users[str(user_id)] = team_name
        self.repository.save(state)

    def team_for_user(self, user_id: int) -> str | None:
        state = self.repository.load()
        return state.registered_users.get(str(user_id))

    def task(self, task_number: int) -> Task | None:
        return self.tasks.get(task_number)

    def task_placements(self, state: GameState, task_number: int) -> list[Completion]:
        return [Completion(**entry) for entry in state.completions.get(str(task_number), [])]

    def submit_completion(self, team_name: str, task_number: int, judge_id: int) -> CompletionResult:
        if not GAME_ACTIVE:
            return CompletionResult(False, "The game is not active. No new submissions are being accepted.")
        if team_name not in self.team_names:
            return CompletionResult(False, "That team is not configured.")
        if task_number not in self.tasks:
            return CompletionResult(False, "That task does not exist.")

        state = self.repository.load()
        team = state.teams[team_name]
        if task_number in team.completed_tasks:
            return CompletionResult(False, "Your team has already completed that task.")

        placements = self.task_placements(state, task_number)
        placement = len(placements) + 1
        points = self._points_for_placement(task_number, placement)
        completion = Completion(
            task_number=task_number,
            team_name=team_name,
            submitted_by=judge_id,
            submitted_at=utc_now_iso(),
            placement=placement,
            points_awarded=points,
        )
        state.completions.setdefault(str(task_number), []).append(completion.__dict__)
        team.completed_tasks.append(task_number)
        team.score += points

        new_lines: list[str] = []
        if points > 0:
            all_lines = self.bingo.completed_lines(self._board_positions(team.completed_tasks))
            for line in sorted(all_lines - set(team.bingo_lines_awarded)):
                team.bingo_lines_awarded.append(line)
                team.score += BINGO_BONUS_POINTS
                new_lines.append(line)

        state.events.append({
            "type": "task_completion",
            "task_number": task_number,
            "team_name": team_name,
            "placement": placement,
            "points_awarded": points,
            "bingo_lines_awarded": new_lines,
            "submitted_by": judge_id,
            "submitted_at": completion.submitted_at,
        })
        self.repository.save(state)

        if points:
            message = f"Task {task_number} recorded. Your team placed {placement} and earned {points} points."
        else:
            message = f"Task {task_number} recorded, but no points remain for this task."
        return CompletionResult(True, message, placement, points, tuple(new_lines))

    @staticmethod
    def _board_positions(task_numbers: Iterable[int]) -> list[int]:
        positions = {number: position for position, number in enumerate(sum(BOARD_LAYOUT, ()), start=1)}
        return [positions[number] for number in task_numbers if number in positions]

    @staticmethod
    def _points_for_placement(task_number: int, placement: int) -> int:
        if task_number == POSE_TASK_NUMBER:
            return POSE_PLACEMENT_POINTS[placement - 1] if placement <= len(POSE_PLACEMENT_POINTS) else 0
        if placement == 1:
            return FIRST_PLACE_POINTS
        if placement == 2:
            return SECOND_PLACE_POINTS
        if placement > MAX_SCORING_PLACES:
            return 0
        return 0

    def render_team_progress(self, team_name: str) -> tuple[int, list[int], list[str]]:
        state = self.repository.load()
        team = state.teams[team_name]
        return team.score, sorted(team.completed_tasks), sorted(team.bingo_lines_awarded)

