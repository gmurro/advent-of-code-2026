# Repo glue around the generic `aoc` CLI (packages/aoc-cli).
Y := 2026
D ?= $(shell TZ=America/New_York date +%d)
N := $(patsubst 0%,%,$(D))
DD := $(shell printf %02d $(N))

login: ## Save the AoC cookie from Chrome into ./.aoc-token (once per December)
	uv run aoc login -o .aoc-token

day: ## Scaffold day D (default: today), fetch input + puzzle text, open it
	@test ! -e src/aoc/day$(DD).py || { echo "src/aoc/day$(DD).py already exists"; exit 1; }
	sed 's/read_input(N)/read_input($(N))/' templates/day.py > src/aoc/day$(DD).py
	sed 's/DD/$(DD)/' templates/test_day.py > tests/test_day$(DD).py
	-uv run aoc input -y $(Y) -d $(N) -o inputs/day$(DD).txt
	-uv run aoc puzzle -y $(Y) -d $(N) -o puzzles/day$(DD).md
	uv run python -m webbrowser -t https://adventofcode.com/$(Y)/day/$(N)

run: ## Run day D on the real input (P=1 or P=2 for just that part's answer)
	uv run python -m aoc.day$(DD) $(P)

submit: ## Submit part P of day D: make submit P=1
	uv run python -m aoc.day$(DD) $(P) | uv run aoc submit $(P) -d $(N) -y $(Y) -

puzzle: ## Refresh puzzles/dayDD.md (after part 1 is solved it has part 2)
	uv run aoc puzzle -y $(Y) -d $(N) -o puzzles/day$(DD).md

test: ## Run all tests
	uv run pytest

check: ## Ruff fix + format, ty
	uv run ruff check --fix . && uv run ruff format . && uv run ty check

.PHONY: login day run submit puzzle test check
