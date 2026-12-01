from pathlib import Path

INPUTS = Path(__file__).resolve().parents[2] / "inputs"


def read_input(day: int) -> str:
    return (INPUTS / f"day{day:02}.txt").read_text()


class InputParsingError(Exception):
    pass
