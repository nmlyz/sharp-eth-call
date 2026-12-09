#!/usr/bin/env python3
"""Publish the single price call this program exists to deliver."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

SENTENCE = (
    "ETH falls tomorrow as U.S. spot ETFs log a 16th straight net outflow "
    "after Dec. 7's $33.6M exit; a trade at Dec. 7's $1,518.40 high "
    "proves this call wrong."
)
OUTPUT_NAME = "entry.txt"
FALLBACK_DIR = "/output"
ENV_DIR = "MAKEFUN_OUTPUT_DIR"
MIN_CHARS = 1
MAX_CHARS = 240
FILE_MODE = 0o644


def gate_payload(text: str) -> bytes:
    """Return the exact payload bytes, or raise if the line breaks the gate."""
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(f"line length {len(text)} outside {MIN_CHARS}-{MAX_CHARS}")
    if not text.strip():
        raise ValueError("line must contain visible characters")
    if "\n" in text or "\r" in text:
        raise ValueError("line must stay on one physical line")
    if any(ord(char) < 0x20 or ord(char) == 0x7F for char in text):
        raise ValueError("line must not carry control characters")
    return (text + "\n").encode("utf-8")


def target_path() -> Path:
    chosen = os.environ.get(ENV_DIR) or FALLBACK_DIR
    return Path(chosen).expanduser() / OUTPUT_NAME


def sync_folder(folder: Path) -> None:
    """Flush the directory entry so the rename itself survives a crash."""
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    descriptor = os.open(folder, flags)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def publish(destination: Path, payload: bytes) -> None:
    """Write via a sibling temp file so readers never see a partial entry."""
    folder = destination.parent
    folder.mkdir(parents=True, exist_ok=True)
    handle, staging = tempfile.mkstemp(dir=folder, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(staging, FILE_MODE)
        os.replace(staging, destination)
        sync_folder(folder)
    except BaseException:
        Path(staging).unlink(missing_ok=True)
        raise


def confirm(destination: Path, payload: bytes) -> None:
    """Read the published file back and demand byte-for-byte equality."""
    observed = destination.read_bytes()
    mode = destination.stat().st_mode & 0o777
    if mode != FILE_MODE:
        raise OSError(f"published mode {mode:04o}, expected {FILE_MODE:04o}")
    if observed != payload:
        raise OSError(
            f"read-back mismatch: {len(observed)} bytes on disk, "
            f"{len(payload)} bytes intended"
        )


def main() -> int:
    payload = gate_payload(SENTENCE)
    destination = target_path()
    publish(destination, payload)
    confirm(destination, payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
