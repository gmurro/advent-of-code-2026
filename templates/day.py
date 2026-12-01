import sys

from aoc.utils import read_input


def part1(data: str) -> int:
    raise NotImplementedError


def part2(data: str) -> int:
    raise NotImplementedError


if __name__ == "__main__":
    data = read_input(N)
    if sys.argv[1:] == ["1"]:
        print(part1(data))
    elif sys.argv[1:] == ["2"]:
        print(part2(data))
    else:
        print("Part 1:", part1(data))
        print("Part 2:", part2(data))
