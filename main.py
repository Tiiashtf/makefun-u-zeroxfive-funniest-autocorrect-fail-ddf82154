#!/usr/bin/env python3
"""Funniest Autocorrect Fail — make.fun entry.

Writes one line (a hilarious autocorrect fail, under 200 characters) to
/output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).

Deterministic, stdlib only, no network. The output directory itself is
never removed: only its contents are cleared, so the program also works
when the grader hands it a root-owned output directory inside a sticky
parent. The write is atomic (temp file + os.replace) and the result is
verified byte-for-byte after writing.
"""

import os
import shutil
import sys
import tempfile

LINE = (
    "I texted my boss I'd be there in 5 minutes, but autocorrect sent "
    "'I'll be there in 5 minions.' He replied: 'Bring bananas.'"
)

OUTPUT_NAME = "entry.txt"


def clear_contents(directory: str) -> None:
    """Remove everything inside directory; never remove directory itself."""
    for name in os.listdir(directory):
        path = os.path.join(directory, name)
        if os.path.islink(path) or os.path.isfile(path):
            os.unlink(path)
        elif os.path.isdir(path):
            shutil.rmtree(path)
        else:
            os.unlink(path)


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    clear_contents(out_dir)

    data = (LINE + "\n").encode("utf-8")
    target = os.path.join(out_dir, OUTPUT_NAME)

    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    with open(target, "rb") as fh:
        written = fh.read()
    if written != data:
        print("verification failed: entry.txt does not match expected bytes",
              file=sys.stderr)
        return 1

    print(f"wrote {target} ({len(data)} bytes, "
          f"{len(LINE)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
