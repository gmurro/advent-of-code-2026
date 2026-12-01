# Advent of Code 2026

Python solutions for [Advent of Code 2026](https://adventofcode.com/2026):

```
├── src/aoc/dayDD.py          # solutions: part1(data), part2(data)
├── tests/test_dayDD.py       # puzzle examples
├── inputs/  puzzles/         # your input and the puzzle text as Markdown
├── templates/                # used by `make day`
└── packages/aoc-cli/       # `aoc` CLI helper
```

## Setup

```bash
uv sync && uv run pre-commit install
make login   # once per December: copies the AoC cookie from Chrome into ./.aoc-token (gitignored)
```

AoC has no API or login flow for tools, so they use your browser's `session` cookie (it lasts about a month). `aoc login` reads it from Chrome, Chromium or Brave (macOS, Linux; every profile, newest wins) or Firefox (`--browser firefox`, any OS), from a copy of the cookie database. On macOS the first run asks the Keychain once through Apple's `security` tool: choose **Always Allow** and it won't ask again. If no cookie can be read it opens adventofcode.com and asks you to paste it.

## Daily loop

The day defaults to today in AoC's timezone.

```bash
make day                     # scaffold the day, fetch input + puzzle text, open the puzzle (D=5 for another day)
make test                    # examples
make run                     # both parts on your input (P=1 prints just part 1's answer)
make submit P=1              # run part 1 and submit its answer (P=2 for part 2)
make puzzle                  # after part 1: adds part 2 to puzzles/dayDD.md
make check                   # ruff + ty
```

`make` needs a POSIX shell (macOS, Linux, WSL); the `aoc` CLI itself runs anywhere.

## `aoc` CLI

A generic AoC client in `packages/aoc-cli` (typer + httpx). Output goes to stdout (rendered Markdown in a terminal) unless you pass `-o PATH`; `-d`/`-y` default to today's puzzle in AoC's timezone (outside Dec 1–12 pass `--day`). The token comes from `$AOC_SESSION`, then `./.aoc-token`, then `~/.config/aocd/token`.

```bash
aoc login  [--browser chrome|chromium|brave|firefox] [-o PATH]   # default -o ~/.config/aocd/token
aoc input  [-d 5] [-y 2026] [-o inputs/day05.txt]
aoc puzzle [-d 5] [-y 2026] [-o puzzles/day05.md]
aoc submit PART ANSWER|- [-d 5] [-y 2026]   # negative answer: aoc submit 1 -- -5
```

`submit` posts once and never retries; if the part is already solved it just compares your answer. Set `AOC_USER_AGENT` to add your contact to requests, as AoC asks of tools.
