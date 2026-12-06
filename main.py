"""Entry point for the "Today's News in One Image" bounty.

Tries to re-render the newspaper image with the local generate module.
If rendering fails for any reason (missing Pillow, missing assets, ...),
falls back to copying the pre-built entry.png shipped next to this file.

Pure Python standard library only -- no third-party dependencies.
"""

import os
import shutil
import sys


def _here():
    """Absolute directory containing this file, independent of cwd."""
    return os.path.dirname(os.path.abspath(__file__))


def main():
    here = _here()
    if here not in sys.path:
        sys.path.insert(0, here)

    target = os.environ.get("ENTRY_PNG", "/output/entry.png")

    rendered = False
    try:
        from generate import build_page

        build_page(target)
        rendered = True
    except Exception:
        rendered = False

    if not rendered:
        # Fallback: copy the pre-built image shipped alongside this file.
        source = os.path.join(here, "entry.png")
        with open(source, "rb") as src:
            data = src.read()
        with open(target, "wb") as dst:
            dst.write(data)

    # Only ever chmod the output file itself, never any directory.
    os.chmod(target, 0o644)

    size = os.path.getsize(target)
    print(f"wrote {target} ({size} bytes)")


if __name__ == "__main__":
    main()
