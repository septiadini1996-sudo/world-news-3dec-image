#!/usr/bin/env python3
"""Entry program for make.fun's "Sum up 3 December's world news in one image".

The repository ships the finished front page as ``entry.png`` (composed by
``compose_front_page.py``, kept alongside for provenance). This program's only
job is to deliver those exact bytes to ``/output/entry.png`` — the rules for
this bounty expressly allow a program that copies an image the repository
holds, and copying guarantees that two runs write byte-identical files.

Standard library only; no network.
"""

import shutil
from pathlib import Path


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    target = Path("/output/entry.png")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


if __name__ == "__main__":
    main()
