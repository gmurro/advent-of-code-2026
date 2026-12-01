# Advent of Code 2026

Python solutions for [Advent of Code 2026](https://adventofcode.com/2026). Inputs live in `inputs/dayDD.txt`, fetched with [aocd](https://github.com/wimglenn/advent-of-code-data).

## Setup

```bash
uv sync && uv run pre-commit install
# AoC session cookie (DevTools → Application → Cookies → session):
mkdir -p ~/.config/aocd && pbpaste > ~/.config/aocd/token
```

## Daily loop

```bash
make day        # scaffold aoc/dayDD.py + tests/test_dayDD.py, fetch input, open puzzle (D=05 for another day)
make input      # re-fetch input only
make test       # example from the puzzle
make run        # real input
```

Submit from code with `from aocd import submit; submit(answer, part="a", day=1, year=2026)`.
