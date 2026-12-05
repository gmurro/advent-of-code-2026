import re
import sys

from aoc.utils import InputParsingError, read_input

# Every button in the input looks like "[...]".
BUTTON_PATTERN = re.compile(r"\[([^\]]+)\]")


def prepare_input(data: str) -> list[str]:
    """Parse the puzzle input into the list of button labels, brackets removed.

    Args:
        data: The raw puzzle input, e.g. "[9] [*9] [/2] [1->9] [oct] [bksp]".

    Returns:
        The labels in input order, e.g. ["9", "*9", "/2", "1->9", "oct", "bksp"].

    Raises:
        InputParsingError: If no button is found.
    """
    buttons = BUTTON_PATTERN.findall(data)
    if not buttons:
        raise InputParsingError("Unexpected input format: no buttons found")
    return buttons


def press(value: int, button: str) -> int:
    """Return the value shown on the screen after pressing a button.

    Working on the digits as a string handles "0" for free: int() drops the
    leading zero, so appending "3" to "0" gives 3 and not "03".

    Args:
        value: The value currently on the screen.
        button: The button label, without brackets.

    Returns:
        The new value on the screen.

    Raises:
        InputParsingError: If the button is not one of the known kinds.
    """
    match button:
        case "oct":
            return int(f"{value:o}")
        case "bksp":
            # Dropping the last digit of a single digit leaves 0.
            return value // 10
        case _ if button.startswith("*"):
            return value * int(button[1:])
        case _ if button.startswith("/"):
            return value // int(button[1:])
        case _ if "->" in button:
            old, new = button.split("->")
            return int(str(value).replace(old, new))
        case _ if button.isdigit():
            return int(f"{value}{button}")
        case _:
            raise InputParsingError(f"Unknown button: [{button}]")


def reachable_values(
    buttons: list[str],
    max_presses: int | None = None,
    max_digits: int | None = None,
) -> set[int]:
    """Every value the screen can show, starting from 0.

    BFS by number of presses: `frontier` holds the values first reached with
    exactly `presses` presses. Values already seen are not expanded again, a
    shorter path to them already covered everything they lead to.

    With a digit limit the values are bounded (at most 10**max_digits of
    them), so the BFS always ends when no new value shows up, even without a
    press limit.

        presses   0      1          2             3
        frontier  {0} -> {9, 81..} -> {99, 729..} -> ... -> {}   stop

    Args:
        buttons: The available button labels.
        max_presses: The maximum number of presses. None means no limit.
        max_digits: How many digits the screen can show. A press that would
            go past it does nothing. None means no limit.

    Returns:
        The distinct reachable values, 0 included (no buttons pushed).
    """
    seen = {0}
    frontier = {0}
    presses = 0
    while frontier and (max_presses is None or presses < max_presses):
        next_frontier = set()
        for value in frontier:
            for button in buttons:
                new_value = press(value, button)
                # Too many digits for the screen: the button does nothing.
                if max_digits is not None and len(str(new_value)) > max_digits:
                    new_value = value
                next_frontier.add(new_value)
        frontier = next_frontier - seen
        seen |= frontier
        presses += 1
    return seen


def part1(data: str) -> int:
    """Sum of every value reachable in at most three button presses."""
    buttons = prepare_input(data)
    return sum(reachable_values(buttons, max_presses=3))


def part2(data: str) -> int:
    """Sum of every value reachable in any number of presses on a 4 digit screen."""
    buttons = prepare_input(data)
    return sum(reachable_values(buttons, max_digits=4))


if __name__ == "__main__":
    data = read_input(5)
    if sys.argv[1:] == ["1"]:
        print(part1(data))
    elif sys.argv[1:] == ["2"]:
        print(part2(data))
    else:
        print("Part 1:", part1(data))
        print("Part 2:", part2(data))
