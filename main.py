#!/usr/bin/env python3
"""Write the one-line entry for: Your Wallet the Day After Payday."""

import os
from pathlib import Path

ENTRY = (
    "I was full yesterday, then you bought $74 sneakers, stuffed $30 in "
    "Cousin Omar's wedding envelope, and renewed the gym you only visit "
    "in your dreams."
)


def validate(entry: str) -> str:
    """Enforce the competition gate before anything is written.

    The gate is UTF-8 text of 1 to 200 characters, not only whitespace.
    We count the trailing newline too, so the file on disk — not just
    the bare line — stays safely inside the limit, and we require a
    single line so the entry reads as exactly one honest line.
    """
    if not entry.strip():
        raise ValueError("entry must not be empty or only whitespace")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    payload = entry + "\n"
    if not 1 <= len(payload) <= 200:
        raise ValueError(
            f"entry with trailing newline is {len(payload)} characters; "
            "the gate allows 1 to 200"
        )
    # Round-trip through UTF-8 so an unencodable character fails here,
    # with a clear message, instead of halfway through the file write.
    payload.encode("utf-8").decode("utf-8")
    return payload


def write_entry(payload: str, output_dir: Path) -> Path:
    """Write the payload into output_dir and verify it by reading back."""
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.txt"
    target.write_text(payload, encoding="utf-8")

    # Read back and verify byte-for-byte: a silent partial write or an
    # encoding surprise should fail loudly here, not at judging time.
    written = target.read_bytes()
    if written != payload.encode("utf-8"):
        raise OSError(f"read-back verification failed for {target}")
    if written.decode("utf-8").strip() != ENTRY:
        raise OSError(f"read-back content mismatch for {target}")
    return target


def main() -> int:
    payload = validate(ENTRY)
    requested = os.environ.get("MAKEFUN_OUTPUT_DIR")
    primary = Path(requested) if requested else Path(".")

    try:
        write_entry(payload, primary)
    except OSError:
        if not requested:
            raise
        # The requested output directory is unusable (missing parent
        # permissions, a file in the way, a read-only mount, ...).
        # Fall back to the current directory rather than losing the
        # entry entirely; if that fails too, let the error surface.
        write_entry(payload, Path("."))

    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
