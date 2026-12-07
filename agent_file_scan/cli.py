import os
import sys
from typing import List, TextIO
from .files import load_snapshot
from .report import render
from .rules import scan


def main(argv: List[str], stdout: TextIO, stderr: TextIO) -> int:
    if len(argv) != 1 or argv[0].startswith('-') or not os.path.isdir(argv[0]):
        stderr.write('error: expected one existing root folder\n')
        return 2
    try:
        snapshot = load_snapshot(argv[0])
        output, code = render(scan(snapshot), len(snapshot.files) + len(snapshot.symlinks) + len(snapshot.special_files) + len(snapshot.oversized_files))
    except OSError:
        stderr.write('error: could not read root\n')
        return 2
    stdout.write(output)
    return code


def main_cli() -> int:
    """Console-script entry point: run with the process argv and standard streams."""
    return main(sys.argv[1:], sys.stdout, sys.stderr)


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:], sys.stdout, sys.stderr))
