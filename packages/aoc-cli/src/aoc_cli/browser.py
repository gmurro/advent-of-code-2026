"""Read the adventofcode.com `session` cookie from a browser on this machine.

Same approach as yt-dlp: copy the cookie database before reading it (the browser
writes it constantly), and on macOS ask the Keychain through Apple's `security`
tool, so one "Always Allow" sticks across Python versions and venvs.
"""

import hashlib
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

DOMAIN = "adventofcode.com"
HOME = Path.home()
# browser: (macOS dir, Linux dir, macOS Keychain name, Linux secret-tool app)
CHROMIUMS = {
    "chrome": ("Google/Chrome", "google-chrome", "Chrome", "chrome"),
    "chromium": ("Chromium", "chromium", "Chromium", "chromium"),
    "brave": (
        "BraveSoftware/Brave-Browser",
        "BraveSoftware/Brave-Browser",
        "Brave",
        "brave",
    ),
}
BROWSERS = (*CHROMIUMS, "firefox")


class BrowserError(Exception):
    """The cookie couldn't be read from this browser."""


def _blocked(path: Path) -> BrowserError:
    # macOS 27 denies other apps' access to browser data silently (no prompt)
    return BrowserError(
        f"macOS blocked this terminal app from reading {path}. Add the terminal "
        "app in System Settings → Privacy & Security → Full Disk Access, then "
        "quit and reopen it"
    )


def _databases(root: Path, *names: str) -> list[Path]:
    """Cookie databases in every profile under root. Unlike glob, which silently
    skips folders it may not read, a permission problem is reported as such."""
    try:
        profiles = [p for p in root.iterdir() if p.is_dir()]
    except FileNotFoundError:
        return []
    except PermissionError:
        raise _blocked(root) from None
    return [p / name for p in profiles for name in names if (p / name).is_file()]


def session_cookie(browser: str) -> str:
    if browser == "firefox":
        return _firefox()
    if sys.platform == "darwin":
        root = HOME / "Library" / "Application Support" / CHROMIUMS[browser][0]
    elif sys.platform.startswith("linux"):
        root = HOME / ".config" / CHROMIUMS[browser][1]
    else:  # Windows Chrome 127+ uses app-bound encryption that tools can't read
        raise BrowserError(
            f"{browser} cookies aren't readable here: use --browser firefox"
        )
    return _chromium(browser, root)


def _query(db: Path, sql: str) -> list[tuple]:
    """Query a copy of the database, never the live file the browser is writing."""
    with tempfile.TemporaryDirectory() as tmp:
        for suffix in ("", "-journal", "-wal", "-shm"):
            if (src := db.with_name(db.name + suffix)).exists():
                try:
                    shutil.copy2(src, Path(tmp) / (db.name + suffix))
                except PermissionError:
                    raise _blocked(src) from None
        # read-write, so SQLite can roll back a half-written journal in the copy
        con = sqlite3.connect(Path(tmp) / db.name)
        try:
            return con.execute(sql).fetchall()
        finally:
            con.close()


def _newest(dbs: list[Path], sql: str) -> tuple:
    """Of the session cookies in all profiles, the most recently used."""
    if not dbs:
        raise BrowserError("no profile found: is this browser installed and used?")
    if not (rows := [row for db in dbs for row in _query(db, sql)]):
        raise BrowserError(
            f"no {DOMAIN} session cookie in {len(dbs)} profile(s). Not logged in, "
            "or just logged in: browsers save new cookies within ~30s, so retry"
        )
    return max(rows, key=lambda row: row[0])


def _firefox() -> str:
    roots = {
        "darwin": [HOME / "Library/Application Support/Firefox/Profiles"],
        "win32": [Path(os.environ.get("APPDATA", HOME)) / "Mozilla/Firefox/Profiles"],
    }.get(
        sys.platform,
        [HOME / ".mozilla/firefox", HOME / "snap/firefox/common/.mozilla/firefox"],
    )
    sql = (
        "select lastAccessed, value from moz_cookies "
        f"where host like '%{DOMAIN}' and name = 'session'"
    )
    dbs = [db for root in roots for db in _databases(root, "cookies.sqlite")]
    return _newest(dbs, sql)[1]


def _chromium(browser: str, root: Path) -> str:
    sql = (
        "select last_access_utc, value, encrypted_value, "
        "(select value from meta where key = 'version') from cookies "
        f"where host_key like '%{DOMAIN}' and name = 'session'"
    )
    dbs = _databases(root, "Cookies", "Network/Cookies")
    _, value, encrypted, version = _newest(dbs, sql)
    if value:  # very old profiles stored it unencrypted
        return value
    plain = _decrypt(encrypted, _key(browser, encrypted[:3]))
    return (plain[32:] if int(version) >= 24 else plain).decode()  # v24: sha256(domain)


def _key(browser: str, prefix: bytes) -> bytes:
    _, _, keychain, app = CHROMIUMS[browser]
    if sys.platform == "darwin":
        command = ["/usr/bin/security", "find-generic-password", "-w"]
        password = _run([*command, "-a", keychain, "-s", f"{keychain} Safe Storage"])
        return hashlib.pbkdf2_hmac("sha1", password, b"saltysalt", 1003, 16)
    # Linux: v10 uses a fixed password; v11 keeps it in the desktop keyring
    password = b"peanuts"
    if prefix == b"v11":
        password = _run(["secret-tool", "lookup", "application", app])
    return hashlib.pbkdf2_hmac("sha1", password, b"saltysalt", 1, 16)


def _run(command: list[str]) -> bytes:
    try:
        result = subprocess.run(command, capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError) as e:
        raise BrowserError(
            f"couldn't get the browser's cookie key ({command[0]}): {e}"
        ) from e
    return result.stdout.strip()


def _decrypt(blob: bytes, key: bytes) -> bytes:
    if blob[:3] not in (b"v10", b"v11"):
        raise BrowserError(f"unsupported cookie encryption {blob[:3]!r}")
    decryptor = Cipher(algorithms.AES(key), modes.CBC(b" " * 16)).decryptor()
    unpadder = padding.PKCS7(128).unpadder()
    padded = decryptor.update(blob[3:]) + decryptor.finalize()
    return unpadder.update(padded) + unpadder.finalize()
