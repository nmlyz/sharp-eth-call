#!/usr/bin/env python3
"""Write the ETH price call to the entry file."""

import os
import sys
import tempfile
from pathlib import Path

MODE = 0o644

CALL = (
    "ETH falls tomorrow as U.S. spot ETFs log a 16th straight net outflow "
    "after Dec. 7's $33.6M exit; a trade at Dec. 7's $1,518.40 high "
    "proves this call wrong."
)


def checked_payload(text: str) -> bytes:
    if not 1 <= len(text) <= 240:
        raise ValueError("call length outside 1-240 characters")
    if not text.strip() or "\n" in text or "\r" in text:
        raise ValueError("call must be one visible line")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("call must not contain control characters")
    return (text + "\n").encode("utf-8")


def main() -> int:
    payload = checked_payload(CALL)
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output").expanduser()
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / "entry.txt"
    fd, staging = tempfile.mkstemp(dir=folder, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(staging, MODE)
        os.replace(staging, destination)
        dir_fd = os.open(folder, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except BaseException:
        Path(staging).unlink(missing_ok=True)
        raise
    if destination.read_bytes() != payload:
        raise OSError("read-back mismatch")
    if destination.stat().st_mode & 0o777 != MODE:
        raise OSError("published mode is not 0644")
    return 0


if __name__ == "__main__":
    sys.exit(main())
