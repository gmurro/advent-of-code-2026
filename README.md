# Advent of Code 2026

My Python solutions to [Advent of Code 2026](https://adventofcode.com/2026).

## Setup

You need [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run pre-commit install
make login   # saves your AoC session cookie from the browser into .aoc-token
```

## Usage

```bash
make day          # create today's files, download input and puzzle (D=5 for another day)
make test         # run the examples
make run          # run both parts on your input (P=1 for only part 1)
make submit P=1   # submit part 1 (P=2 for part 2)
make puzzle       # download part 2 of the puzzle after solving part 1
make check        # lint and type-check
```

## Project structure

```
src/aoc/dayDD.py      solution: part1(data), part2(data)
tests/test_dayDD.py   tests on the puzzle examples
inputs/  puzzles/     puzzle inputs and texts
templates/            templates for `make day`
packages/aoc-cli/     small CLI to download inputs and submit answers
```

## References

- [Advent of Code](https://adventofcode.com/2026/about)
- [uv](https://docs.astral.sh/uv/), [ruff](https://docs.astral.sh/ruff/), [ty](https://docs.astral.sh/ty/), [pytest](https://docs.pytest.org/), [pre-commit](https://pre-commit.com/)
- [Typer](https://typer.tiangolo.com/) and [HTTPX](https://www.python-httpx.org/), used by the CLI
