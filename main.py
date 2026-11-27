#!/usr/bin/env python3
"""Copy the pre-rendered entry.png into MAKEFUN_OUTPUT_DIR.

Stdlib only (os, shutil): the grader runs with no third-party packages,
so this file must not import PIL, numpy or anything else. The image is
rendered at build time by gen.py (PIL) and committed as entry.png.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)  # readable by every user, including the scorer


if __name__ == "__main__":
    main()
