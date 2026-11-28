#!/usr/bin/env python3
"""News front page entrypoint.

The front page image is stored in the repository as base85 text
(frontpage.b85) because the repository transport only carries text files.
This entrypoint decodes that text back into the original PNG bytes and
writes the image to the output directory.

Standard library only. No network, no clock, no randomness.
"""
import base64
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENCODED = HERE / "frontpage.b85"
OUTPUT_NAME = "entry.png"


def main() -> int:
    encoded = ENCODED.read_text(encoding="ascii").strip()
    image = base64.b85decode(encoded.encode("ascii"))
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / OUTPUT_NAME).write_bytes(image)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
