"""aoc: Advent of Code from the terminal."""

import sys
from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from enum import StrEnum
from pathlib import Path
from typing import Annotated

import httpx
import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.markup import escape

from aoc_cli import api, browser

app = typer.Typer(
    help="Advent of Code from the terminal: login, input, puzzle text, submit.",
    no_args_is_help=True,
    context_settings={"help_option_names": ["-h", "--help"]},
)
out, err = Console(), Console(stderr=True)

Day = Annotated[
    int | None, typer.Option("--day", "-d", min=1, max=25, help="Default: today")
]
Year = Annotated[int | None, typer.Option("--year", "-y", help="Default: this event")]
Output = Annotated[
    Path | None, typer.Option("--output", "-o", help="Write to a file, not stdout")
]


Browser = StrEnum("Browser", {name: name for name in browser.BROWSERS})


def resolve(day: int | None, year: int | None) -> tuple[int, int]:
    """Default to today's puzzle, judged in AoC's timezone (unlocks 00:00 EST)."""
    now = datetime.now(timezone(timedelta(hours=-5)))
    if day is None:
        if now.month != 12 or now.day > 12:  # 12 puzzles per event since 2025
            raise api.AocError("no puzzle today: pass --day (and --year)")
        day = now.day
        err.print(f"[dim]Day {day} (today; pick another with --day)[/]")
    return day, year or (now.year if now.month == 12 else now.year - 1)


@contextmanager
def errors() -> Generator[None]:
    """Turn expected failures into one red line and exit code 1."""
    try:
        yield
    except (api.AocError, httpx.HTTPError, OSError, ValueError) as e:
        err.print(f"[red]✗ {escape(str(e))}[/]")
        raise typer.Exit(1) from None


def write(text: str, output: Path | None) -> None:
    if output is None:
        sys.stdout.write(text)
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text)
    err.print(f"Saved {output}")


@app.command()
def login(
    from_: Annotated[
        Browser, typer.Option("--browser", help="Browser you're logged in with")
    ] = Browser["chrome"],
    output: Annotated[Path, typer.Option("--output", "-o")] = api.TOKEN_FILES[1],
) -> None:
    """Copy your AoC session cookie from the browser into a token file."""
    try:
        token = browser.session_cookie(from_.value)
    except (browser.BrowserError, OSError, ValueError) as e:
        err.print(f"[yellow]Could not read {from_.value}: {escape(str(e))}[/]")
        err.print("Opening adventofcode.com: log in, copy the `session` cookie")
        typer.launch(api.BASE_URL)  # AoC has no login flow for CLIs: last resort
        token = typer.prompt("session", hide_input=True)
    with errors():
        api.save_token(token, output)
    err.print(f"[green]✓[/] Saved session token to {output}")  # never the token


@app.command("input")
def input_(day: Day = None, year: Year = None, output: Output = None) -> None:
    """Download your puzzle input."""
    with errors(), api.client(api.find_token()) as http:
        day, year = resolve(day, year)
        write(api.fetch_input(http, year, day), output)


@app.command()
def puzzle(day: Day = None, year: Year = None, output: Output = None) -> None:
    """Puzzle text as Markdown (part 2 appears once part 1 is solved)."""
    with errors(), api.client(api.find_token()) as http:
        day, year = resolve(day, year)
        text = api.to_markdown(api.fetch_page(http, year, day), year, day)
        if output is None and out.is_terminal:
            out.print(Markdown(text))
        else:
            write(text, output)


@app.command()
def submit(
    part: Annotated[int, typer.Argument(min=1, max=2)],
    answer: Annotated[
        str, typer.Argument(help="The answer, - to read stdin; negative: -- -5")
    ],
    day: Day = None,
    year: Year = None,
) -> None:
    """Submit an answer once; refuses repeats and answers already ruled out."""
    if answer == "-":
        answer = sys.stdin.read()
    with errors(), api.client(api.find_token()) as http:
        day, year = resolve(day, year)
        result = api.submit(http, year, day, part, answer)
    if result.verdict is api.Verdict.CORRECT:
        out.print(f"[green]✓ {escape(result.message)}[/]")
        return
    err.print(f"[red]✗ {result.verdict}:[/] {escape(result.message)}")
    raise typer.Exit(1)


def main() -> None:
    app()
