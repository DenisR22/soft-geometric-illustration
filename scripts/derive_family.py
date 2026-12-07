#!/usr/bin/env python3
"""Derive a new colour family (accent, light background, pastel) for the style.

Usage:
    python3 derive_family.py "#FADBC8"                 # from a soft pastel (the usual way)
    python3 derive_family.py --from-accent "#E7A27C"   # from an accent you already like
    python3 derive_family.py "#F5EABB" --drop 0.35     # yellows: smaller drop, or they turn mustard

Rules, measured on the five official families:
    light  = pastel mixed 50% with white
    accent = same hue as the pastel, saturation x0.9, darkened until its relative
             luminance is ~42% below the pastel's (official families: 35-45%)
Check the result by eye with preview.py; nudge by hand if the hue turns muddy.
Standard library only.
"""
import argparse
import colorsys
import sys

DROP = 0.42  # target relative-luminance drop from pastel to accent
SAT = 0.9


def rgb(h):
    h = h.strip().lstrip("#")
    if len(h) != 6:
        raise SystemExit(f"expected a 6-digit hex colour, got #{h}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hx(t):
    return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, round(c * 255))) for c in t))


def lum(t):
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in t)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def with_lum(h, s, target):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if lum(colorsys.hls_to_rgb(h, mid, s)) < target:
            lo = mid
        else:
            hi = mid
    return colorsys.hls_to_rgb(h, (lo + hi) / 2, s)


def from_pastel(p, drop=DROP):
    h, _, s = colorsys.rgb_to_hls(*p)
    accent = with_lum(h, min(1.0, s * SAT), lum(p) * (1 - drop))
    light = tuple((c + 1) / 2 for c in p)
    return accent, light, p


def from_accent(a, drop=DROP):
    h, _, s = colorsys.rgb_to_hls(*a)
    pastel = with_lum(h, min(1.0, s / SAT), min(0.95, lum(a) / (1 - drop)))
    light = tuple((c + 1) / 2 for c in pastel)
    return a, light, pastel


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("colour", help="pastel (default) or accent with --from-accent")
    ap.add_argument("--from-accent", action="store_true")
    ap.add_argument("--drop", type=float, default=DROP, help="luminance drop pastel → accent (0.35–0.45)")
    args = ap.parse_args()
    accent, light, pastel = (from_accent if args.from_accent else from_pastel)(rgb(args.colour), args.drop)
    drop = 1 - lum(accent) / lum(pastel)
    print(f"accent  {hx(accent)}   (in the SVG)")
    print(f"light   {hx(light)}   (background behind the SVG)")
    print(f"pastel  {hx(pastel)}   (optional frame around)")
    print(f"luminance drop pastel → accent: {drop:.0%} (official families: 35–45%)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
