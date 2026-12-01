import sys
from datetime import datetime
from pathlib import Path

import httpx
import pytest
from aoc_cli import api, browser, cli
from aoc_cli.cli import app
from typer.testing import CliRunner

PAGE = """<main>
<article class="day-desc"><h2>--- Day 3: Some Title ---</h2>
<p>Read <a href="/2026/about">this</a>, find <em>the answer</em> to <code>x</code>:</p>
<pre><code>1
2
</code></pre></article>
{solved}
</main>"""
PART2 = """<p>Your puzzle answer was <code>42</code>.</p>
<article class="day-desc"><h2 id="part2">--- Part Two ---</h2>
<p>Now <em>twice</em>.</p></article>"""
LOGGED_OUT = '<a href="/2026/auth/login">[Log In]</a>'
RIGHT = "<article><p>That's the right answer! [Continue to Part Two]</p></article>"
HIGH = (
    "<main><article><p>That's not the right answer; your answer is too high. "
    '<a href="/2026/day/3">[Return to Day 3]</a></p></article></main>'
)
LOW = HIGH.replace("too high", "too low")
SOON = (
    "<main><article><p>You gave an answer too recently; you have to wait. "
    "You have 41s left to wait.</p></article></main>"
)


class FakeAoc:
    """Stands in for adventofcode.com: one puzzle page, a queue of POST replies."""

    def __init__(self, page: str, replies: tuple[str, ...] = ()):
        self.page, self.replies, self.posts = page, list(replies), []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            self.posts.append(dict(httpx.QueryParams(request.content.decode())))
            return httpx.Response(200, text=self.replies.pop(0))
        if request.url.path.endswith("/input"):
            if "session=good" not in request.headers.get("cookie", ""):
                return httpx.Response(400, text="Please log in")
            return httpx.Response(200, text="1\n2\n")
        if request.url.path == "/2026/day/3":
            return httpx.Response(200, text=self.page)
        return httpx.Response(404)

    def client(self, token: str | None) -> httpx.Client:
        return httpx.Client(
            base_url=api.BASE_URL,
            cookies={"session": token} if token else None,
            transport=httpx.MockTransport(self),
        )


@pytest.fixture
def aoc(monkeypatch, tmp_path):
    """A fake AoC and a token; tests run in tmp_path."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AOC_SESSION", "good")
    monkeypatch.setattr(api, "TOKEN_FILES", (Path(".aoc-token"),))  # not your real one
    fake = FakeAoc(PAGE.format(solved=""))
    monkeypatch.setattr(api, "client", fake.client)
    return fake


def run(*args: str, stdin: str | None = None):
    return CliRunner().invoke(app, list(args), input=stdin)


def test_to_markdown_both_parts():
    md = api.to_markdown(PAGE.format(solved=PART2), 2026, 3)
    assert (
        md
        == """\
# Day 3 - Advent of Code 2026

### Some Title

#### --- Puzzle 1 ---

Read [this](https://adventofcode.com/2026/about), find _the answer_ to `x`:

```
1
2
```

#### --- Puzzle 2 ---

Now _twice_.
"""
    )


@pytest.mark.parametrize(
    ("html", "verdict"),
    [
        (RIGHT, api.Verdict.CORRECT),
        (HIGH, api.Verdict.TOO_HIGH),
        (LOW, api.Verdict.TOO_LOW),
        (SOON, api.Verdict.TOO_SOON),
        (
            "<article><p>You don't seem to be solving the right level.</p></article>",
            api.Verdict.WRONG_LEVEL,
        ),
        ("<p>???</p>", api.Verdict.UNKNOWN),
    ],
)
def test_parse_reply(html, verdict):
    result = api.parse_reply(html)
    assert result.verdict is verdict
    assert "[Return to" not in result.message


def test_puzzle_and_input_to_files(aoc, tmp_path):
    assert run("puzzle", "-y", "2026", "-d", "3", "-o", "p/day03.md").exit_code == 0
    assert (tmp_path / "p/day03.md").read_text().startswith("# Day 3")
    assert run("input", "-y", "2026", "-d", "3", "-o", "in.txt").exit_code == 0
    assert (tmp_path / "in.txt").read_text() == "1\n2\n"


def test_input_without_token_fails_cleanly(aoc, monkeypatch):
    monkeypatch.delenv("AOC_SESSION")
    result = run("input", "-y", "2026", "-d", "3")
    assert result.exit_code == 1
    assert "aoc login" in result.output


def test_token_file_in_cwd_is_used(aoc, monkeypatch, tmp_path):
    monkeypatch.delenv("AOC_SESSION")
    api.save_token("from-file", tmp_path / ".aoc-token")
    assert api.find_token() == "from-file"
    if sys.platform != "win32":  # Windows has no POSIX permission bits
        assert (tmp_path / ".aoc-token").stat().st_mode & 0o077 == 0


def test_submit_correct_from_stdin(aoc):
    aoc.replies = [RIGHT]
    result = run("submit", "1", "-", "-y", "2026", "-d", "3", stdin="7\n")
    assert result.exit_code == 0, result.output
    assert aoc.posts == [{"level": "1", "answer": "7"}]


def test_submit_already_solved_compares_without_posting(aoc):
    aoc.page = PAGE.format(solved=PART2)
    assert run("submit", "1", "42", "-y", "2026", "-d", "3").exit_code == 0
    assert run("submit", "1", "41", "-y", "2026", "-d", "3").exit_code == 1
    assert aoc.posts == []


@pytest.mark.parametrize(
    ("page", "args", "message"),
    [
        (PAGE.format(solved=""), ["2", "5"], "solve part 1 first"),
        (PAGE.format(solved=LOGGED_OUT), ["1", "5"], "aoc login"),
        (PAGE.format(solved=""), ["1", " "], "empty answer"),
    ],
)
def test_submit_refuses_before_posting(aoc, page, args, message):
    aoc.page = page
    result = run("submit", *args, "-y", "2026", "-d", "3")
    assert result.exit_code == 1
    assert message in result.output
    assert aoc.posts == []


def test_input_with_rejected_token_fails_cleanly(aoc, monkeypatch):
    monkeypatch.setenv("AOC_SESSION", "expired")
    result = run("input", "-y", "2026", "-d", "3")
    assert result.exit_code == 1
    assert "refused the session token" in result.output


def test_submit_refuses_multi_value_stdin(aoc):
    piped = "Part 1: 7\nPart 2: 9\n"  # e.g. `make run | aoc submit 1 -`
    result = run("submit", "1", "-", "-y", "2026", "-d", "3", stdin=piped)
    assert result.exit_code == 1
    assert "single value" in result.output
    assert aoc.posts == []


@pytest.mark.parametrize(
    ("now", "expected"),
    [
        ("2026-12-05T00:30", (5, 2026)),
        ("2026-12-20T10:00", None),
        ("2027-01-03T10:00", None),
    ],
)
def test_default_day_is_only_during_the_event(monkeypatch, now, expected):
    class FakeNow(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.fromisoformat(now).replace(tzinfo=tz)

    monkeypatch.setattr(cli, "datetime", FakeNow)
    if expected:
        assert cli.resolve(None, None) == expected
    else:
        with pytest.raises(api.AocError, match="pass --day"):
            cli.resolve(None, None)
    assert cli.resolve(7, None)[1] == 2026  # Jan 2027 still means the 2026 event


def test_login_falls_back_to_site_and_paste(monkeypatch, tmp_path):
    def unreadable(name):
        raise browser.BrowserError("no adventofcode.com session cookie")

    opened = []
    monkeypatch.setattr(browser, "session_cookie", unreadable)
    monkeypatch.setattr(cli.typer, "launch", lambda url: opened.append(url))
    token_file = tmp_path / "token"
    result = run("login", "-o", str(token_file), stdin="pasted-token\n")
    assert result.exit_code == 0, result.output
    assert opened == ["https://adventofcode.com"]
    assert token_file.read_text() == "pasted-token\n"
    assert "pasted-token" not in result.output  # hidden prompt, never echoed


def test_login_reads_browser_without_prompting(monkeypatch, tmp_path):
    monkeypatch.setattr(browser, "session_cookie", lambda name: "from-chrome")
    monkeypatch.setattr(cli.typer, "launch", lambda url: pytest.fail("opened site"))
    result = run("login", "-o", str(tmp_path / "token"))
    assert result.exit_code == 0, result.output
    assert (tmp_path / "token").read_text() == "from-chrome\n"
