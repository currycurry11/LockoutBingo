from pathlib import Path

from lockout_bingo.game import BingoCalculator, LockoutBingoService
from lockout_bingo.repository import GameStateRepository


def test_bingo_calculator_finds_rows_columns_and_diagonals():
    calculator = BingoCalculator()
    assert "row-1" in calculator.completed_lines([1, 2, 3, 4, 5])
    assert "column-1" in calculator.completed_lines([1, 6, 11, 16, 21])
    assert "diagonal-main" in calculator.completed_lines([1, 7, 13, 19, 25])
    assert "diagonal-other" in calculator.completed_lines([5, 9, 13, 17, 21])


def test_first_and_second_completion_receive_points(tmp_path: Path):
    repository = GameStateRepository(tmp_path, ("Red", "Blue", "Green", "Yellow"))
    service = LockoutBingoService(repository)
    first = service.submit_completion("Red", 1, 111)
    second = service.submit_completion("Blue", 1, 222)
    third = service.submit_completion("Green", 1, 333)
    assert first.points_awarded > second.points_awarded > third.points_awarded
    assert third.points_awarded == 0

