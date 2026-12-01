import pytest

from aoc.day01 import part1, part2

EXAMPLE = """\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


def test_part1():
    assert part1(EXAMPLE) == 186276


@pytest.mark.skip(reason="part 2 locked")
def test_part2():
    assert part2(EXAMPLE) == ...
