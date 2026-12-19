"""Telegram message and inline-keyboard rendering."""

from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from .config import BOARD_LAYOUT, BOARD_SIZE
from .game import LockoutBingoService
from .models import GameState


class BoardRenderer:
    def __init__(self, service: LockoutBingoService):
        self.service = service

    def board_text(self, team_name: str | None = None) -> str:
        state = self.service.repository.load()
        completed = set(state.teams[team_name].completed_tasks) if team_name else set()
        rows: list[str] = ["<b>LOCKOUT BINGO</b>", ""]
        for row in range(BOARD_SIZE):
            cells = []
            for column in range(BOARD_SIZE):
                number = BOARD_LAYOUT[row][column]
                placements = self.service.task_placements(state, number)
                if number in completed:
                    symbol = "✅"
                elif number != 28 and len(placements) >= 2:
                    symbol = "🔒"
                elif placements:
                    symbol = "🟨"
                else:
                    symbol = "⬜"
                cells.append(f"{symbol} {number:02d}")
            rows.append("  ".join(cells))
        rows.append("")
        rows.append("✅ Your team completed  🟨 Reduced points  🔒 No points remaining  ⬜ Available")
        if team_name:
            rows.append(f"Team view: <b>{team_name}</b>")
        return "\n".join(rows)

    def board_keyboard(self, judge: bool = False) -> InlineKeyboardMarkup:
        rows: list[list[InlineKeyboardButton]] = []
        for row in range(BOARD_SIZE):
            buttons = []
            for column in range(BOARD_SIZE):
                number = BOARD_LAYOUT[row][column]
                buttons.append(InlineKeyboardButton(f"{number:02d}", callback_data=f"task:{number}"))
            rows.append(buttons)
        rows.append([InlineKeyboardButton("🔄 Refresh", callback_data="board")])
        rows.append([InlineKeyboardButton("📋 My progress", callback_data="progress")])
        return InlineKeyboardMarkup(rows)

    def task_text(self, task_number: int, team_name: str | None = None, judge: bool = False) -> str:
        task = self.service.task(task_number)
        if task is None:
            return "That task does not exist."
        state = self.service.repository.load()
        placements = self.service.task_placements(state, task_number)
        lines = [f"<b>Task {task.number}: {task.name}</b>", "", f"<b>Location:</b> {task.location}", "", task.instructions, ""]
        if judge and task.judge_details:
            lines.extend(["<b>Judge details</b>", task.judge_details, ""])
        if team_name and task_number in state.teams[team_name].completed_tasks:
            lines.append("✅ Your team has recorded this task.")
        elif task_number != 28 and len(placements) >= 2:
            lines.append("🔒 The scoring places for this task are filled.")
        elif placements:
            lines.append("🟨 First place is taken; reduced points may remain.")
        else:
            lines.append("⬜ No team has recorded this task yet.")
        return "\n".join(lines)

