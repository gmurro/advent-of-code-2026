import hashlib
import sqlite3

import pytest
from aoc_cli import browser
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KEY = hashlib.pbkdf2_hmac("sha1", b"test-password", b"saltysalt", 1003, 16)


def encrypt(plain: bytes) -> bytes:
    padder = padding.PKCS7(128).padder()
    data = padder.update(plain) + padder.finalize()
    encryptor = Cipher(algorithms.AES(KEY), modes.CBC(b" " * 16)).encryptor()
    return b"v10" + encryptor.update(data) + encryptor.finalize()


def chrome_profile(root, profile, version, cookies):
    """A Chromium cookie DB: cookies = [(host, name, last_access, plaintext)]."""
    (root / profile).mkdir(parents=True)
    con = sqlite3.connect(root / profile / "Cookies")
    con.execute("create table meta (key, value)")
    con.execute("insert into meta values ('version', ?)", (str(version),))
    con.execute(
        "create table cookies (host_key, name, value, encrypted_value, last_access_utc)"
    )
    for host, name, last_access, plain in cookies:
        prefix = hashlib.sha256(host.encode()).digest() if version >= 24 else b""
        con.execute(
            "insert into cookies values (?, ?, '', ?, ?)",
            (host, name, encrypt(prefix + plain), last_access),
        )
    con.commit()
    con.close()


@pytest.fixture
def key(monkeypatch):
    monkeypatch.setattr(browser, "_key", lambda name, prefix: KEY)


def test_chromium_picks_newest_profile_and_strips_v24_hash(tmp_path, key):
    chrome_profile(
        tmp_path, "Default", 24, [(".adventofcode.com", "session", 1, b"old")]
    )
    chrome_profile(
        tmp_path,
        "Profile 1",
        24,
        [
            (".adventofcode.com", "session", 9, b"newest"),
            (".adventofcode.com", "other", 99, b"not-this"),
            (".example.com", "session", 99, b"not-this-either"),
        ],
    )
    assert browser._chromium("chrome", tmp_path) == "newest"


def test_chromium_before_v24_has_no_hash_prefix(tmp_path, key):
    chrome_profile(
        tmp_path, "Default", 23, [(".adventofcode.com", "session", 1, b"abc")]
    )
    assert browser._chromium("chrome", tmp_path) == "abc"


def test_not_logged_in_is_a_clear_error(tmp_path, key):
    chrome_profile(tmp_path, "Default", 24, [(".example.com", "session", 1, b"x")])
    with pytest.raises(browser.BrowserError, match="Not logged in"):
        browser._chromium("chrome", tmp_path)


def test_live_database_is_never_opened(tmp_path, key, monkeypatch):
    chrome_profile(tmp_path, "Default", 24, [(".adventofcode.com", "session", 1, b"x")])
    opened = []
    real_connect = sqlite3.connect
    monkeypatch.setattr(
        browser.sqlite3, "connect", lambda p, *a: opened.append(p) or real_connect(p)
    )
    browser._chromium("chrome", tmp_path)
    assert opened and all(tmp_path not in p.parents for p in opened)


def test_macos_key_comes_from_apple_security_tool(monkeypatch):
    # /usr/bin/security has a stable signature: one "Always Allow" sticks
    calls = []
    monkeypatch.setattr(browser.sys, "platform", "darwin")
    monkeypatch.setattr(browser, "_run", lambda cmd: calls.append(cmd) or b"pw")
    assert browser._key("chrome", b"v10") == hashlib.pbkdf2_hmac(
        "sha1", b"pw", b"saltysalt", 1003, 16
    )
    assert calls[0][0] == "/usr/bin/security"
    assert calls[0][-2:] == ["-s", "Chrome Safe Storage"]


def test_firefox_cookies_are_plain(tmp_path, monkeypatch):
    monkeypatch.setattr(browser.sys, "platform", "linux")
    monkeypatch.setattr(browser, "HOME", tmp_path)
    for profile, last, value in (("a.default", 1, "old"), ("b.release", 5, "new")):
        db = tmp_path / ".mozilla/firefox" / profile / "cookies.sqlite"
        db.parent.mkdir(parents=True)
        con = sqlite3.connect(db)
        con.execute("create table moz_cookies (host, name, value, lastAccessed)")
        con.execute(
            "insert into moz_cookies values ('.adventofcode.com', 'session', ?, ?)",
            (value, last),
        )
        con.commit()
        con.close()
    assert browser.session_cookie("firefox") == "new"


def test_windows_chrome_points_to_firefox(monkeypatch):
    monkeypatch.setattr(browser.sys, "platform", "win32")
    with pytest.raises(browser.BrowserError, match="firefox"):
        browser.session_cookie("chrome")


def test_no_profile_is_a_different_error_than_no_cookie(tmp_path, key):
    with pytest.raises(browser.BrowserError, match="no profile found"):
        browser._chromium("chrome", tmp_path)


def test_permission_denied_is_reported_not_hidden(tmp_path, key, monkeypatch):
    chrome_profile(tmp_path, "Default", 24, [(".adventofcode.com", "session", 1, b"x")])

    def denied(self):
        raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr(browser.Path, "iterdir", denied)
    with pytest.raises(browser.BrowserError, match="Full Disk Access"):
        browser._chromium("chrome", tmp_path)
