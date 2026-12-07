#!/usr/bin/env python3
"""Export an illustration to PNG for places that don't display SVG (email newsletters, some
social platforms, slide tools).

Usage:
    python3 export_png.py NEW.svg [OUT.png] [--size 800] [--bg auto|#HEX]

--size  output side in pixels (default 800: sharp at 400 CSS px on retina screens)
--bg    auto (default) = the SVG's own background if it has one, else the light tone of its
        family, because a PNG has no page tint behind it. Pass a hex colour to replace the
        file's own background with that tone.
Animated illustrations are exported in their final, fully drawn state.
Uses the same rasterizers as preview.py. Standard library only.
"""
import argparse
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from preview import accent_of, light_for, own_background, rasterize, standalone, static, strip_background  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--size", type=int, default=800)
    ap.add_argument("--bg", default="auto")
    args = ap.parse_args()

    src = os.path.abspath(args.svg)
    raw = open(src, encoding="utf-8").read()
    out = os.path.abspath(args.out or os.path.splitext(src)[0] + ".png")
    if args.bg == "auto":
        bg = own_background(raw) or light_for(accent_of(raw))
    else:
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", args.bg):
            print(f"--bg expects auto or a 6-digit hex colour, got {args.bg!r}")
            return 2
        bg = args.bg.upper()
        raw = strip_background(raw)  # the file's own background would cover the new tone

    tmp = tempfile.mkdtemp()
    wrapper = os.path.join(tmp, "export.svg")
    open(wrapper, "w", encoding="utf-8").write(standalone(static(raw), bg, args.size))
    backend = rasterize(wrapper, out, args.size, args.size)
    if not backend:
        print("No rasterizer found (install cairosvg or rsvg-convert, or use a browser screenshot).")
        return 1
    print(f"{out}  ({args.size}×{args.size}, background {bg}, rendered with {backend})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
