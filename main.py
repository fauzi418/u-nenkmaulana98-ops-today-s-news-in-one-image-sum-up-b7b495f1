#!/usr/bin/env python3
"""Entrypoint: render the Sunday 6 December 2026 front page.

Runs fully offline. All news text, photos and fonts are shipped in this
repository; the page builder in generate.py composes them into a single
1024x1024 PNG at /output/entry.png.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generate import build_page

if __name__ == "__main__":
    target = os.environ.get("ENTRY_PNG", "/output/entry.png")
    out = build_page(target)
    size = Path(out).stat().st_size
    print(f"wrote {out} ({size} bytes)")
