D ?= $(shell date +%d)
N := $(patsubst 0%,%,$(D))

.PHONY: day input run test lint

day: ## Scaffold day D (default: today), fetch input, open puzzle
	@test ! -e src/aoc/day$(D).py || { echo "src/aoc/day$(D).py already exists"; exit 1; }
	sed 's/read_input(N)/read_input($(N))/' templates/day.py > src/aoc/day$(D).py
	sed 's/DD/$(D)/' templates/test_day.py > tests/test_day$(D).py
	-$(MAKE) input D=$(D)
	open https://adventofcode.com/2026/day/$(N)

input: ## Fetch input for day D via aocd (needs ~/.config/aocd/token)
	uv run aocd $(N) 2026 > inputs/.tmp && mv inputs/.tmp inputs/day$(D).txt || { rm -f inputs/.tmp; exit 1; }

run: ## Run day D on the real input
	uv run python -m aoc.day$(D)

test: ## Test day D on the example
	uv run pytest tests/test_day$(D).py

lint: ## Ruff fix + format, mypy
	uv run ruff check --fix . && uv run ruff format . && uv run mypy
