"""Advent of Code over HTTP: session token, input, puzzle text, answers.

AoC has no API: everything is the website, authenticated by the `session` cookie.
"""

import os
import re
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import httpx
from bs4 import BeautifulSoup
from markdownify import markdownify

BASE_URL = "https://adventofcode.com"
# ./.aoc-token (per repo) wins over the user-wide file aocd also uses.
TOKEN_FILES = (Path(".aoc-token"), Path.home() / ".config" / "aocd" / "token")
# AoC asks automated tools to say who they are; set AOC_USER_AGENT to add a contact.
USER_AGENT = os.environ.get("AOC_USER_AGENT", "aoc-cli (python-httpx)")


class AocError(Exception):
    """Something the user can fix: no token, puzzle locked, answer refused..."""


class Verdict(StrEnum):
    CORRECT = "correct"
    TOO_HIGH = "too high"
    TOO_LOW = "too low"
    WRONG = "wrong"
    TOO_SOON = "too soon"
    WRONG_LEVEL = "wrong level"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Result:
    verdict: Verdict
    message: str


def find_token() -> str | None:
    if token := os.environ.get("AOC_SESSION"):
        return token.strip()
    return next((p.read_text().strip() for p in TOKEN_FILES if p.is_file()), None)


def save_token(token: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(mode=0o600)  # create it private before the secret goes in
    path.chmod(0o600)
    path.write_text(token.strip() + "\n")


def client(token: str | None) -> httpx.Client:
    return httpx.Client(
        base_url=BASE_URL,
        cookies={"session": token} if token else None,
        headers={"User-Agent": USER_AGENT},
        timeout=30,
    )


def _check(response: httpx.Response) -> str:
    if response.status_code == 404:
        raise AocError(f"{response.url} not found: is the puzzle unlocked yet?")
    if response.status_code in (400, 500) and "/input" in response.url.path:
        raise AocError("AoC refused the session token: run `aoc login`")
    response.raise_for_status()
    return response.text


def fetch_input(http: httpx.Client, year: int, day: int) -> str:
    if "session" not in http.cookies:
        raise AocError("no session token: run `aoc login`")
    return _check(http.get(f"/{year}/day/{day}/input"))


def fetch_page(http: httpx.Client, year: int, day: int) -> str:
    return _check(http.get(f"/{year}/day/{day}"))


def to_markdown(html: str, year: int, day: int) -> str:
    articles = BeautifulSoup(html, "html.parser").select("article.day-desc")
    if not articles:
        raise AocError(f"no puzzle text on the page for {year} day {day}")
    title = articles[0].h2.get_text() if articles[0].h2 else ""
    out = [
        f"# Day {day} - Advent of Code {year}",
        f"### {title.strip('- ').split(': ', 1)[-1]}",
    ]
    for part, article in enumerate(articles, 1):
        for h2 in article.select("h2"):
            h2.decompose()
        for a in article.select("a[href^='/']"):
            a["href"] = f"{BASE_URL}{a['href']}"
        body = markdownify(str(article), heading_style="ATX", strong_em_symbol="_")
        out += [f"#### --- Puzzle {part} ---", body.strip()]
    return "\n\n".join(out) + "\n"


def solved_answers(html: str) -> list[str]:
    """Answers AoC already accepted, in part order ("Your puzzle answer was ...")."""
    paragraphs = BeautifulSoup(html, "html.parser").find_all("p")
    return [
        p.code.get_text()
        for p in paragraphs
        if p.code and p.get_text().startswith("Your puzzle answer was")
    ]


def parse_reply(html: str) -> Result:
    article = BeautifulSoup(html, "html.parser").article
    text = " ".join((article or BeautifulSoup(html, "html.parser")).get_text().split())
    if "That's the right answer" in text:
        verdict = Verdict.CORRECT
    elif "too high" in text:
        verdict = Verdict.TOO_HIGH
    elif "too low" in text:
        verdict = Verdict.TOO_LOW
    elif "That's not the right answer" in text:
        verdict = Verdict.WRONG
    elif "You gave an answer too recently" in text:
        verdict = Verdict.TOO_SOON
    elif "You don't seem to be solving the right level" in text:
        verdict = Verdict.WRONG_LEVEL
    else:
        verdict = Verdict.UNKNOWN
    # keep AoC's own explanation, minus the "[Return to Day N]" link
    return Result(verdict, re.sub(r"\s*\[Return to .*?\]", "", text))


def submit(http: httpx.Client, year: int, day: int, part: int, answer: str) -> Result:
    """Submit once, never retries; skips the POST if the part is already solved."""
    if not (answer := answer.strip()):
        raise AocError("empty answer, nothing submitted")
    if len(answer.split()) != 1:  # e.g. a whole "Part 1: ...\nPart 2: ..." piped in
        raise AocError(f"answer must be a single value, got {answer!r}")
    page = fetch_page(http, year, day)
    if f"/{year}/auth/login" in page:
        raise AocError("not logged in (missing or expired token): run `aoc login`")
    known = solved_answers(page)
    if len(known) >= part:
        verdict = Verdict.CORRECT if known[part - 1] == answer else Verdict.WRONG
        return Result(verdict, f"Part {part} is already solved: {known[part - 1]}")
    if len(known) < part - 1:
        raise AocError(f"solve part {part - 1} first")

    # one POST, no retry: a timeout may still have been an accepted submission
    form = {"level": part, "answer": answer}
    reply = http.post(f"/{year}/day/{day}/answer", data=form)
    return parse_reply(_check(reply))
