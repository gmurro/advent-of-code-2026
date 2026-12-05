from aoc.day05 import part1, part2

EXAMPLE = """\
[9] [*9] [/2] [1->9] [oct] [bksp]
"""


def test_part1():
    assert part1(EXAMPLE) == 4268


def test_part2():
    assert part2(EXAMPLE) == 35332647
