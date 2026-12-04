import sys

from aoc.utils import InputParsingError, read_input

COLORS = frozenset("roygbv")
ILLEGIBLE = "?"
SYMBOLS = COLORS | {ILLEGIBLE}


def prepare_input(data: str) -> list[str]:
    """Parse the puzzle input into a list of barcodes, one per line.

    Args:
        data: The raw puzzle input.

    Returns:
        The barcodes, in input order.

    Raises:
        InputParsingError: If a line is empty or contains something other
            than a color or '?'.
    """
    barcodes = [line.strip() for line in data.strip().splitlines()]
    for line_number, barcode in enumerate(barcodes, start=1):
        if not barcode or not set(barcode) <= SYMBOLS:
            raise InputParsingError(
                f"Unexpected barcode at line {line_number}: {barcode!r}"
            )
    return barcodes


def is_valid_instruction_length(barcode: str, length: int) -> bool:
    """Return whether `length` instructions repeated can print the barcode.

    The printer repeats the instructions, so position i of the barcode is
    printed by instruction i % length. Every position that falls on the same
    instruction must then show the same color, ignoring the illegible ones.

    Example with "o??v???y" and length=5:

        position    0 1 2 3 4 5 6 7
        barcode     o ? ? v ? ? ? y
        instruction 0 1 2 3 4 0 1 2

        instruction 0 -> o ?   ok
        instruction 1 -> ? ?   ok, any color
        instruction 2 -> ? y   ok
        instruction 3 -> v     ok
        instruction 4 -> ?     ok

    Args:
        barcode: The barcode to reprint.
        length: How many instructions the printer gets.

    Returns:
        True if no instruction has to print two different colors.
    """
    return all(
        len(set(barcode[instruction::length]) - {ILLEGIBLE}) <= 1
        for instruction in range(length)
    )


def min_instructions(barcode: str) -> int:
    """Fewest instructions needed to reprint the barcode.

    Args:
        barcode: The barcode to reprint.

    Returns:
        The smallest length that passes is_valid_instruction_length.
    """
    for length in range(1, len(barcode)):
        if is_valid_instruction_length(barcode, length):
            return length
    # One instruction per position always reproduces the barcode.
    return len(barcode)


def part1(data: str) -> int:
    """Total instructions required to reprint every barcode."""
    barcodes = prepare_input(data)
    return sum(min_instructions(barcode) for barcode in barcodes)


def part2(data: str) -> int:
    """Instructions required to reprint the whole document as one barcode.

    Same problem as part 1, the newlines were just noise: joining the lines
    gives a single barcode (20000 colors in the real input).
    """
    barcode = "".join(prepare_input(data))
    return min_instructions(barcode)


if __name__ == "__main__":
    data = read_input(4)
    if sys.argv[1:] == ["1"]:
        print(part1(data))
    elif sys.argv[1:] == ["2"]:
        print(part2(data))
    else:
        print("Part 1:", part1(data))
        print("Part 2:", part2(data))
