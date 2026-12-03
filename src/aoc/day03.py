import sys
from enum import StrEnum

from aoc.utils import InputParsingError, read_input


class Cell(StrEnum):
    """What a single position of the forest map contains."""

    TREE = "#"
    GROUND = "."


def prepare_input(data: str) -> list[list[str]]:
    """Parse the puzzle input into a grid of cells, indexed as grid[row][col].

    Raises:
        InputParsingError: If a character is neither '#' nor '.'.
    """
    try:
        return [[Cell(col) for col in row.strip()] for row in data.strip().splitlines()]
    except Exception as e:
        raise InputParsingError("Unexpected input formatting") from e


def is_grid_aligned_square(
    grid: list[list[Cell]], row: int, col: int, side: int
) -> bool:
    """Return whether all four corners of a grid-aligned square are trees.

    Args:
        grid: The map, indexed as grid[row][col].
        row: Row of the top-left corner.
        col: Column of the top-left corner.
        side: Distance between corners (1 = adjacent cells). Must keep the
            square inside the grid.

    Returns:
        True if the cells at (row, col), (row, col + side), (row + side, col)
        and (row + side, col + side) all contain a tree.
    """
    return (
        grid[row][col] == Cell.TREE
        and grid[row][col + side] == Cell.TREE
        and grid[row + side][col] == Cell.TREE
        and grid[row + side][col + side] == Cell.TREE
    )


def is_grid_rotated_square(
    grid: list[list[Cell]], row: int, col: int, side: int, rotation_shift: int
) -> bool:
    """Return whether all four corners of a possibly rotated square are trees.

    The square is built from its top corner A and the edge vector
    A -> B = (rotation_shift, side), i.e. `rotation_shift` rows down and
    `side` columns right. Turning that vector by 90 degrees gives the other
    edge A -> C = (side, -rotation_shift): the two numbers swap places and
    one changes sign. D closes the square: D = B + (A -> C).

    Example with side=3, rotation_shift=1 (puzzle 2, second example):

        . A . . .      A = (row,                         col)
        . . . . B      B = (row + rotation_shift,        col + side)
        . . . . .      C = (row + side,                  col - rotation_shift)
        C . . . .      D = (row + side + rotation_shift, col + side - rotation_shift)
        . . . D .

    With rotation_shift=0 this is the grid-aligned square of part 1.

    Args:
        grid: The map, indexed as grid[row][col].
        row: Row of the top corner A.
        col: Column of the top corner A.
        side: Columns moved from A to B. Equals the edge length only when
            rotation_shift is 0
        rotation_shift: Rows moved from A to B, i.e. how much the square is
            tilted. 0 means not rotated.
    """
    return (
        grid[row][col] == Cell.TREE
        and grid[row + rotation_shift][col + side] == Cell.TREE
        and grid[row + side][col - rotation_shift] == Cell.TREE
        and grid[row + side + rotation_shift][col + side - rotation_shift] == Cell.TREE
    )


def part1(data: str) -> int:
    """
    Count the grid-aligned squares whose four corners are trees.
    """
    grid = prepare_input(data)
    square_count = 0
    size = len(grid)  # the map is square: rows == columns

    trees = {
        (r, c)
        for r, row in enumerate(grid)
        for c, cell in enumerate(row)
        if cell == Cell.TREE
    }

    for r, c in trees:
        # The farthest corner is (r + side, c + side). Both coordinates must be
        # <= size - 1, so side <= size - 1 - max(r, c)
        for side in range(1, size - max(r, c)):
            if is_grid_aligned_square(grid, r, c, side):
                square_count += 1
    return square_count


def part2(data: str) -> int:
    """
    Count the squares at any rotation whose four corners are trees.
    """
    grid = prepare_input(data)
    square_count = 0
    size = len(grid)  # the map is square: rows == columns

    trees = {
        (r, c)
        for r, row in enumerate(grid)
        for c, cell in enumerate(row)
        if cell == Cell.TREE
    }

    # side has the same bounds as in part 1. Keeping C and D inside the grid
    # (corners as in is_grid_rotated_square) bounds rotation_shift:
    #
    #   { c - rotation_shift >= 0              C col
    #   { r + side + rotation_shift < size     D row
    #   { c + side - rotation_shift >= 0       D col
    #
    # Isolating rotation_shift:
    #
    #   { rotation_shift <= c
    #   { rotation_shift < size - r - side
    #   { rotation_shift <= c + side           already implied by the first
    #
    #   0         c     size - r - side
    #   *---------*                        rotation_shift <= c
    #   *---------------o                  rotation_shift < size - r - side
    #   *=========*                        both

    for r, c in trees:
        for side in range(1, size - max(r, c)):
            for rotation_shift in range(0, min(size - r - side, c + 1)):
                if is_grid_rotated_square(grid, r, c, side, rotation_shift):
                    square_count += 1
    return square_count


if __name__ == "__main__":
    data = read_input(3)
    if sys.argv[1:] == ["1"]:
        print(part1(data))
    elif sys.argv[1:] == ["2"]:
        print(part2(data))
    else:
        print("Part 1:", part1(data))
        print("Part 2:", part2(data))
