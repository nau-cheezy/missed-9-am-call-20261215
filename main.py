#!/usr/bin/env python3
"""Emit the one-line excuse for missing the 9 am call.

The excuse in entry.txt is deliberately checkable rather than
grand: the wrong week's meeting link was clicked at 9:00 sharp,
and the wait happened alone in an empty room. The closing image,
a surprise party nobody showed up for, carries the embarrassment
without blaming anyone else.

This script reads that line from entry.txt in its own folder,
verifies it is a single line of at most 280 characters, writes it
unchanged to $MAKEFUN_OUTPUT_DIR/entry.txt (or /output/entry.txt
when the variable is unset, mode 0644) and prints it.

Only the standard library is used. There is no network access,
no randomness and no reading of the clock, so every run emits
identical bytes and the output can be diffed against entry.txt.
"""

import os
import sys
from pathlib import Path

# One line, 280 characters at most. The file's final newline is
# not part of the excuse and is excluded from the count.
LIMIT = 280


def read_entry() -> str:
    """Return the entry text stored beside this script.

    The path is anchored to the script's own directory, not the
    caller's working directory, so the same command works from
    the repository root, from inside the folder, or from the
    bounty runner's sandbox.
    """
    folder = Path(__file__).resolve().parent
    text = (folder / "entry.txt").read_text(encoding="utf-8")
    # Remove one trailing newline only. A second one would mean
    # a blank line in the entry, which the checks below reject
    # instead of quietly absorbing.
    return text[:-1] if text.endswith("\n") else text


def main() -> int:
    entry = read_entry()

    if not entry.strip():
        print("entry.txt holds no excuse", file=sys.stderr)
        return 1

    # The bounty asks for one line. Extra lines, carriage
    # returns or stray padding would spend the character budget
    # on nothing and change the judged text, so they fail here
    # with the actual length reported for a quick fix.
    if "\n" in entry or "\r" in entry or entry != entry.strip():
        print(
            "excuse must be a single unpadded line "
            f"(got {len(entry)} characters)",
            file=sys.stderr,
        )
        return 1

    # Never truncate to fit: cutting this excuse short would
    # remove the party image at the end, which is the point.
    if len(entry) > LIMIT:
        print(
            f"excuse has {len(entry)} characters, limit is {LIMIT}",
            file=sys.stderr,
        )
        return 1

    # The missed call was at nine, and the excuse earns its keep
    # by naming 9:00; guard that detail so an edit cannot drop
    # the one verifiable fact the line depends on.
    if "9:00" not in entry:
        print("excuse never names 9:00", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"

    # Byte-for-byte copy of entry.txt, final newline included,
    # so the collected output and the repository file agree.
    target.write_text(entry + "\n", encoding="utf-8")
    os.chmod(target, 0o644)
    print(entry)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
