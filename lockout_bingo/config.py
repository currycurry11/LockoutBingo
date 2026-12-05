"""Game configuration.

This file is intentionally simple to edit before camp. The game board is fixed
in code, while live results are written to data/game_state.json and
data/scores.json.
"""

from dataclasses import dataclass


GAME_NAME = "Lockout Bingo"
GAME_ACTIVE = True
BOARD_SIZE = 5

# Adjust these values to match the final camp rules.
FIRST_PLACE_POINTS = 100
SECOND_PLACE_POINTS = 50
BINGO_BONUS_POINTS = 100
MAX_SCORING_PLACES = 2

# Replace these with the actual Telegram user IDs of the four team judges.
# A judge ID is assigned to exactly one team.
JUDGE_TEAM_BY_TELEGRAM_ID: dict[int, str] = {
    1321164486: "Red",
    222222222: "Blue",
    333333333: "Green",
    444444444: "Yellow",
}

TEAM_NAMES = ("Red", "Blue", "Green", "Yellow")
TEAM_CODES = {
    "RED": "Red",
    "BLUE": "Blue",
    "GREEN": "Green",
    "YELLOW": "Yellow",
}


@dataclass(frozen=True)
class TaskDefinition:
    number: int
    name: str
    instructions: str


# Replace these examples with the real 25 tasks before the game.
TASKS = tuple(
    TaskDefinition(i, f"Task {i}", f"Replace the instructions for task {i} in config.py.")
    for i in range(1, 26)
)

if len(TASKS) != BOARD_SIZE * BOARD_SIZE:
    raise ValueError("TASKS must contain exactly 25 tasks for a 5x5 board.")

