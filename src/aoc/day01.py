import sys
from collections import Counter
from functools import reduce
from operator import mul

from aoc.utils import InputParsingError, read_input


def prepare_input(data: str) -> list[int]:
    try:
        return [int(line.strip()) for line in data.strip().splitlines()]
    except Exception as e:
        raise InputParsingError("Unexpected input format") from e


def get_most_frequent(data: list[int], k: int) -> list[tuple[int, int]]:
    return Counter(data).most_common(k)


def get_least_frequent(data: list[int], k: int) -> list[tuple[int, int]]:
    return Counter(data).most_common()[: -k - 1 : -1]


def part1(data: str) -> int:
    input = prepare_input(data)
    frequencies = get_most_frequent(input, 3)
    return reduce(mul, [id for id, _ in frequencies])


def part2(data: str) -> int:
    input = prepare_input(data)
    frequencies = get_least_frequent(input, 3)
    return reduce(mul, [id for id, _ in frequencies])


if __name__ == "__main__":
    data = read_input(1)
    if sys.argv[1:] == ["1"]:
        print(part1(data))
    elif sys.argv[1:] == ["2"]:
        print(part2(data))
    else:
        print("Part 1:", part1(data))
        print("Part 2:", part2(data))
