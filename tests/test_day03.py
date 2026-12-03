from aoc.day03 import part1, part2


def test_part1_one_square_big_corners():
    grid = """\
#...#
.....
.....
.....
#...#
"""
    assert part1(grid) == 1


def test_part1_one_square_offset():
    grid = """\
.#..#
.....
.....
.#..#
.....
"""
    assert part1(grid) == 1


def test_part1_one_square_adjacent():
    grid = """\
.....
.....
.##..
.##..
.....
"""
    assert part1(grid) == 1


def test_part1_one_square_among_noise():
    grid = """\
#.###
.##.#
##.##
.#.#.
.##.#
"""
    assert part1(grid) == 1


def test_part1_two_squares_nested():
    grid = """\
#..#
.##.
.##.
#..#
"""
    assert part1(grid) == 2


def test_part1_two_squares_shared_corner():
    grid = """\
#...#
.....
..#.#
.....
#.#.#
"""
    assert part1(grid) == 2


def test_part1_two_squares_overlapping():
    grid = """\
#...#..
.......
..#...#
.......
#...#..
.......
..#...#
"""
    assert part1(grid) == 2


def test_part1_two_squares_separate():
    grid = """\
.##..
.##.#
.....
#.##.
..##.
"""
    assert part1(grid) == 2


def test_part1_five_squares():
    grid = """\
#.#.#
.....
#.#.#
.....
#.#.#
"""
    assert part1(grid) == 5


def test_part1_full_grid():
    grid = """\
#####
#####
#####
#####
#####
"""
    assert part1(grid) == 30


def test_part2_one_square_axis_aligned():
    grid = """\
#...#
.....
.....
.....
#...#
"""
    assert part2(grid) == 1


def test_part2_one_square_tilted():
    grid = """\
.#...
....#
.....
#....
...#.
"""
    assert part2(grid) == 1


def test_part2_one_square_diamond():
    grid = """\
..#..
.....
#...#
.....
..#..
"""
    assert part2(grid) == 1


def test_part2_one_square_tilted_large():
    grid = """\
....#..
.......
#......
.......
......#
.......
..#....
"""
    assert part2(grid) == 1


def test_part2_six_squares_lattice():
    grid = """\
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#
"""
    assert part2(grid) == 6


def test_part2_six_squares_rotated_lattice():
    grid = """\
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..
"""
    assert part2(grid) == 6


def test_part2_five_squares_among_noise():
    grid = """\
#.###
.##.#
##.##
.#.#.
.##.#
"""
    assert part2(grid) == 5


def test_part2_full_grid():
    grid = """\
#######
#######
#######
#######
#######
#######
#######
"""
    assert part2(grid) == 196
