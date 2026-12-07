#!/usr/bin/env python3
"""Render a new illustration next to reference examples, and measure it.

Usage:
    python3 preview.py NEW.svg [--examples week,route-map,segmented-names]
                               [--bg "#EAF1FA"] [--out DIR] [--all-stats]
    python3 preview.py NEW.svg --examples draft-a.svg,draft-b.svg,week   # compare variants

--examples takes names from references/examples/ or paths to any SVG (your other drafts).

First prints the check_svg.py lint report for NEW. Then writes into DIR
(default: <system temp>/soft-geometric-preview/<name>/):
    sheet.svg     static square contact sheet: NEW at 400px (top left); NEW at 160px, and if
                  animated its first frame and a mid-animation frame; then the examples at 160px
                  (right column, then rows of three below)
    sheet.png     the same, rasterized — open it with your image-reading tool to look at it
    preview.html  live page (real <img> loading, animation running) for any browser

Then prints, for NEW and each example, measured on the light background at 400px:
    span   = bounding box of everything drawn, as % of the frame
    cover  = painted pixels, as % of the frame
    accent / white / ink / neutral = share of the painted pixels
Compare NEW against the examples, not against absolute numbers; a "note" line flags where
NEW falls outside the ranges the examples share (ink share, span, cover).

Rasterizers tried in order: cairosvg (Python), rsvg-convert, resvg, inkscape,
Chrome/Chromium/Edge/Brave headless, qlmanage (macOS). If none works, only the .svg/.html
files are written: open preview.html in a browser instead. Standard library only.
"""
import argparse
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_svg import FAMILIES, ACCENT_TO_FAMILY, INK, WHITE, NEUTRAL  # noqa: E402
from check_svg import main as lint  # noqa: E402
from derive_family import from_accent, hx, rgb  # noqa: E402

SKILL_DIR = os.path.dirname(HERE)
EXAMPLES_DIR = os.path.join(SKILL_DIR, "references", "examples")
TEMPLATE = os.path.join(SKILL_DIR, "assets", "preview.html")
DEFAULT_EXAMPLES = ["segmented-names", "week", "route-map"]
KNOWN_TONES = {INK, WHITE, NEUTRAL} | {t for f in FAMILIES.values() for t in f.values()}

PAD, GAP, BIG, SMALL = 16, 12, 400, 160


# ---------------------------------------------------------------- svg helpers
def accent_of(raw):
    """The family accent: the first colour that is neither ink/white/neutral nor a known
    background tone — and never the file's own background (a custom family's light tone)."""
    bg = own_background(raw)
    for c in re.findall(r"#[0-9A-Fa-f]{6}\b", raw):
        c = c.upper()
        if c == bg or c in (INK, WHITE, NEUTRAL):
            continue
        if c not in KNOWN_TONES or c in ACCENT_TO_FAMILY:
            return c
    return None


def light_for(accent):
    fam = ACCENT_TO_FAMILY.get(accent)
    if fam:
        return FAMILIES[fam]["light"]
    if not accent:
        return "#F2F2F2"
    # custom family: same derivation as derive_family.py (accent → pastel → pastel mixed 50% with white)
    return hx(from_accent(rgb(accent))[1])


BG_RE = re.compile(r"(<svg[^>]*>\s*)<rect ([^>]*)/>")


def _bg_match(raw):
    m = BG_RE.search(raw)
    if m and re.search(r'width="400"', m.group(2)) and re.search(r'height="400"', m.group(2)) \
            and not re.search(r'\b(x|y)="[1-9]', m.group(2)):
        return m
    return None


def own_background(raw):
    m = _bg_match(raw)
    if m:
        f = re.search(r'fill="(#[0-9A-Fa-f]{6})"', m.group(2))
        return f.group(1).upper() if f else None
    return None


def strip_background(raw):
    """The same SVG without its built-in background rect (to put it on another tone)."""
    m = _bg_match(raw)
    return raw[:m.start()] + m.group(1) + raw[m.end():] if m else raw


def inner(raw, prefix):
    body = re.sub(r"^\s*(<\?xml[^>]*>)?\s*<svg[^>]*>", "", raw, count=1)
    body = re.sub(r"</svg>\s*$", "", body)
    body = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', body)
    body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', body)
    body = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{prefix}{m.group(1)})", body)
    return body


def animated_classes(raw):
    css = "".join(re.findall(r"<style[^>]*>(.*?)</style>", raw, re.S))
    return set(re.findall(r"\.([A-Za-z_][\w-]*)\s*\{[^}]*animation", css))


def static(raw):
    """Final state: drop <style>, so animated strokes are fully drawn."""
    return re.sub(r"<style[^>]*>.*?</style>", "", raw, flags=re.S)


def first_frame(raw):
    """What a thumbnail grabbed at t=0 sees: the animated strokes are not drawn yet."""
    out = static(raw)
    for cls in animated_classes(raw):
        out = re.sub(r'<[a-z]+\b[^>]*\bclass="(?:[^"]*\s)?' + re.escape(cls) + r'(?:\s[^"]*)?"[^>]*/>', "", out)
    return out


def mid_frame(raw, offset=0.5):
    """Animated strokes half drawn (classes renamed so the frozen style stays local to this tile)."""
    out = static(raw)
    css = ""
    for cls in animated_classes(raw):
        out = re.sub(r'class="((?:[^"]*\s)?)' + re.escape(cls) + r'((?:\s[^"]*)?)"',
                     lambda m: f'class="{m.group(1)}mid-{cls}{m.group(2)}"', out)
        css += f".mid-{cls}{{stroke-dasharray:1;stroke-dashoffset:{offset}}}"
    return re.sub(r"(<svg[^>]*>)", lambda m: m.group(1) + f"<style>{css}</style>", out, count=1)


def tile(raw, x, y, size, bg, prefix):
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 400 400">'
            f'<clipPath id="{prefix}clip"><rect width="400" height="400" rx="10"/></clipPath>'
            f'<g clip-path="url(#{prefix}clip)"><rect width="400" height="400" fill="{bg}"/>'
            f"{inner(raw, prefix)}</g></svg>")


def standalone(raw, bg, size=400):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="{size}" height="{size}">'
            f'<rect width="400" height="400" fill="{bg}"/>{inner(raw, "s-")}</svg>')


# ---------------------------------------------------------------- rasterizers
def _run(cmd, timeout=90):
    try:
        return subprocess.run(cmd, capture_output=True, timeout=timeout).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def r_cairosvg(svg, png, w, h):
    try:
        import cairosvg  # type: ignore
    except Exception:
        return False
    cairosvg.svg2png(url=svg, write_to=png, output_width=w, output_height=h)
    return True


def r_rsvg(svg, png, w, h):
    return bool(shutil.which("rsvg-convert")) and _run(["rsvg-convert", "-w", str(w), "-h", str(h), "-o", png, svg])


def r_resvg(svg, png, w, h):
    return bool(shutil.which("resvg")) and _run(["resvg", "-w", str(w), "-h", str(h), svg, png])


def r_inkscape(svg, png, w, h):
    return bool(shutil.which("inkscape")) and _run(
        ["inkscape", svg, "--export-type=png", f"--export-filename={png}", "-w", str(w), "-h", str(h)])


CHROMES = [os.environ.get("CHROME", ""), "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
           "microsoft-edge", "brave-browser",
           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
           "/Applications/Chromium.app/Contents/MacOS/Chromium",
           "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
           "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"]


def r_chrome(svg, png, w, h):
    for c in CHROMES:
        exe = c if c and os.path.isfile(c) else (shutil.which(c) if c else None)
        if exe and _run([exe, "--headless", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
                         f"--screenshot={png}", "--default-background-color=00000000", "file://" + svg]):
            return True
    return False


def r_qlmanage(svg, png, w, h):
    if sys.platform != "darwin" or not shutil.which("qlmanage"):
        return False
    tmp = tempfile.mkdtemp()
    _run(["qlmanage", "-t", "-s", str(max(w, h)), "-o", tmp, svg])
    out = os.path.join(tmp, os.path.basename(svg) + ".png")
    if not os.path.exists(out):
        return False
    if w != h:  # qlmanage only renders square documents at 1:1
        return False
    shutil.move(out, png)
    shutil.rmtree(tmp, ignore_errors=True)
    return True


BACKENDS = [("cairosvg", r_cairosvg), ("rsvg-convert", r_rsvg), ("resvg", r_resvg), ("inkscape", r_inkscape),
            ("chrome-headless", r_chrome), ("qlmanage", r_qlmanage)]
_working = []


def rasterize(svg, png, w, h):
    order = _working + [b for b in BACKENDS if b not in _working]
    for name, fn in order:
        try:
            if os.path.exists(png):
                os.remove(png)
            if fn(svg, png, w, h) and os.path.exists(png) and os.path.getsize(png) > 0:
                if (name, fn) not in _working:
                    _working.insert(0, (name, fn))
                return name
        except Exception:
            continue
    return None


# ---------------------------------------------------------------- png reading
def read_png(path):
    """Yield rows of (r, g, b) tuples, alpha composited on white. 8/16-bit, non-interlaced."""
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos, idat, plte, ihdr = 8, [], None, None
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype, chunk = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", chunk)
        elif ctype == b"PLTE":
            plte = chunk
        elif ctype == b"IDAT":
            idat.append(chunk)
        elif ctype == b"IEND":
            break
    w, h, depth, ctype, _, _, interlace = ihdr
    if interlace or depth not in (8, 16) or (ctype == 3 and depth != 8):
        raise ValueError("unsupported PNG layout")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    bpp = channels * depth // 8
    raw = zlib.decompress(b"".join(idat))
    stride = w * bpp
    prev = bytearray(stride)
    i = 0
    for _ in range(h):
        f = raw[i]
        line = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        if f == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x - bpp]) & 255
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif f == 3:
            for x in range(stride):
                left = line[x - bpp] if x >= bpp else 0
                line[x] = (line[x] + ((left + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = line
        step = depth // 8
        row = []
        for x in range(w):
            px = [line[x * bpp + k * step] for k in range(channels)]
            if ctype == 0:
                rgb, a = (px[0],) * 3, 255
            elif ctype == 4:
                rgb, a = (px[0],) * 3, px[1]
            elif ctype == 3:
                rgb, a = tuple(plte[px[0] * 3:px[0] * 3 + 3]), 255
            elif ctype == 2:
                rgb, a = tuple(px), 255
            else:
                rgb, a = tuple(px[:3]), px[3]
            if a < 255:
                rgb = tuple((c * a + 255 * (255 - a)) // 255 for c in rgb)
            row.append(rgb)
        yield row


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def measure(png, bg, accent):
    tones = {"bg": hex_rgb(bg), "ink": hex_rgb(INK), "white": hex_rgb(WHITE), "neutral": hex_rgb(NEUTRAL)}
    if accent:
        tones["accent"] = hex_rgb(accent)
    cache, counts = {}, {k: 0 for k in tones}
    x0 = y0 = 10 ** 9
    x1 = y1 = -1
    total = 0
    for y, row in enumerate(read_png(png)):
        for x, rgb in enumerate(row):
            total += 1
            name = cache.get(rgb)
            if name is None:
                name = min(tones, key=lambda k: sum((a - b) ** 2 for a, b in zip(rgb, tones[k])))
                cache[rgb] = name
            counts[name] += 1
            if name != "bg":
                x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
    painted = total - counts["bg"]
    if not painted:
        return None
    side = round(total ** 0.5)
    span = (x1 - x0 + 1) * (y1 - y0 + 1) / (side * side)
    share = lambda k: counts.get(k, 0) / painted
    return {"span": span, "cover": painted / total, "accent": share("accent"), "white": share("white"),
            "ink": share("ink"), "neutral": share("neutral")}


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg")
    ap.add_argument("--examples", default=",".join(DEFAULT_EXAMPLES),
                    help="comma-separated example names from references/examples (without .svg)")
    ap.add_argument("--bg", help="show NEW on this tone instead of its own background "
                                 "(default: its own background, else the light tone of its family)")
    ap.add_argument("--out", help="output directory")
    ap.add_argument("--all-stats", action="store_true", help="measure every example, not only the ones shown")
    args = ap.parse_args()

    new_path = os.path.abspath(args.svg)
    new_raw = open(new_path, encoding="utf-8").read()
    name = os.path.splitext(os.path.basename(new_path))[0]
    out = os.path.abspath(args.out or os.path.join(tempfile.gettempdir(), "soft-geometric-preview", name))
    os.makedirs(out, exist_ok=True)

    accent = accent_of(new_raw)
    if args.bg:  # show NEW on another tone: its own background rect would cover it
        new_raw = strip_background(new_raw)
    bg = (args.bg or own_background(new_raw) or light_for(accent)).upper()
    examples = []
    for ex in [e.strip() for e in args.examples.split(",") if e.strip()]:
        p = os.path.abspath(ex) if os.path.isfile(ex) else \
            os.path.join(EXAMPLES_DIR, ex if ex.endswith(".svg") else ex + ".svg")
        if os.path.exists(p) and os.path.abspath(p) != new_path:
            raw = open(p, encoding="utf-8").read()
            examples.append((os.path.basename(p), p, raw, own_background(raw) or light_for(accent_of(raw))))
        elif not os.path.exists(p):
            print(f"(skipping unknown example {ex!r})")

    print("lint")
    lint([new_path])

    is_animated = bool(animated_classes(new_raw))
    small = [("NEW", static(new_raw), bg)]
    if is_animated:
        small.append(("NEW first frame", first_frame(new_raw), bg))
        small.append(("NEW mid-animation", mid_frame(new_raw), bg))
    small += [(fn, static(raw), ebg) for fn, _, raw, ebg in examples]

    # square sheet (some rasterizers rescale non-square documents): big tile top-left,
    # two small tiles in the column to its right, then rows of three small tiles below
    slots = [(PAD + BIG + GAP, PAD), (PAD + BIG + GAP, PAD + SMALL + GAP)]
    names = ["right column, top", "right column, bottom"]
    row = 0
    while len(slots) < len(small):
        y = PAD + BIG + GAP + row * (SMALL + GAP)
        for c in range(3):
            slots.append((PAD + c * (SMALL + GAP), y))
            names.append(f"bottom row {row + 1}, position {c + 1}")
        row += 1
    side = max(PAD + BIG + GAP + SMALL + PAD,
               max(y for _, y in slots[:len(small)]) + SMALL + PAD)
    width = height = side
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {side} {side}" width="{side}" height="{side}">',
             f'<rect width="{side}" height="{side}" fill="#FAFAFA"/>',
             tile(static(new_raw), PAD, PAD, BIG, bg, "big-")]
    legend = [f"big tile, top left: {name}.svg at 400px on {bg}"]
    for i, (label, raw, tbg) in enumerate(small):
        x, y = slots[i]
        parts.append(tile(raw, x, y, SMALL, tbg, f"t{i}-"))
        legend.append(f"{names[i]}: {label} at 160px on {tbg}")
    parts.append("</svg>")
    sheet_svg = os.path.join(out, "sheet.svg")
    open(sheet_svg, "w", encoding="utf-8").write("".join(parts))

    # live html page from the template
    try:
        tpl = open(TEMPLATE, encoding="utf-8").read()
    except OSError:
        tpl = "<!doctype html><meta charset=utf-8><!-- tiles --><!-- /tiles -->"
    uri = lambda p: "file://" + p
    imgs = [f'<img class="lg" src="{uri(new_path)}" style="background:{bg}">',
            f'<img class="sm" src="{uri(new_path)}" style="background:{bg}">']
    imgs += [f'<img class="sm" src="{uri(p)}" style="background:{ebg}">' for _, p, _, ebg in examples]
    html = re.sub(r"<!-- tiles -->.*?<!-- /tiles -->", "<!-- tiles -->\n" + "\n".join(imgs) + "\n<!-- /tiles -->",
                  tpl, flags=re.S)
    html_path = os.path.join(out, "preview.html")
    open(html_path, "w", encoding="utf-8").write(html)

    sheet_png = os.path.join(out, "sheet.png")
    backend = rasterize(sheet_svg, sheet_png, width, height)
    print(f"sheet.svg     {sheet_svg}")
    print(f"preview.html  {html_path}")
    if backend:
        print(f"sheet.png     {sheet_png}   (rendered with {backend})")
    else:
        print("sheet.png     — no rasterizer found (install cairosvg or rsvg-convert, or open preview.html in a browser)")
    print("layout        " + "\n              ".join(legend))

    if not backend:
        return 0

    # stats
    targets = [(f"NEW {name}.svg", static(new_raw), bg, accent)]
    pool = examples
    if args.all_stats:
        pool = []
        for fn in sorted(os.listdir(EXAMPLES_DIR)):
            if fn.endswith(".svg"):
                p = os.path.join(EXAMPLES_DIR, fn)
                raw = open(p, encoding="utf-8").read()
                pool.append((fn, p, raw, own_background(raw) or light_for(accent_of(raw))))
    targets += [(f"ex  {fn}", static(raw), ebg, accent_of(raw)) for fn, _, raw, ebg in pool]
    print("\n                                    span  cover  accent  white   ink  neutral")
    notes = []
    for label, raw, tbg, acc in targets:
        tmp_svg = os.path.join(out, "_measure.svg")
        tmp_png = os.path.join(out, "_measure.png")
        open(tmp_svg, "w", encoding="utf-8").write(standalone(raw, tbg))
        if not rasterize(tmp_svg, tmp_png, 400, 400):
            print(f"{label:<34}  (could not render)")
            continue
        try:
            s = measure(tmp_png, tbg, acc)
        except ValueError as exc:
            print(f"{label:<34}  (could not read PNG: {exc})")
            continue
        if not s:
            print(f"{label:<34}  (nothing drawn)")
            continue
        print(f"{label:<34}  {s['span']:>4.0%}  {s['cover']:>5.0%}  {s['accent']:>6.0%}  {s['white']:>5.0%}"
              f"  {s['ink']:>4.0%}  {s['neutral']:>7.0%}")
        if label.startswith("NEW"):
            notes = style_notes(s)
        for p in (tmp_svg, tmp_png):
            if os.path.exists(p):
                os.remove(p)
    print("span = bbox of the drawing / frame · cover = painted / frame · color shares are of the painted area")
    for n in notes:
        print(f"  note  NEW: {n}")
    return 0


def style_notes(s):
    """Where NEW falls outside the ranges the examples share (see references/palette.md)."""
    notes = []
    if s["ink"] > 0.31:
        notes.append(f"ink is {s['ink']:.0%} of the painted area (examples: ~9–30%) — fine only if the "
                     "black element is the single, small subject")
    if s["span"] < 0.58:
        notes.append(f"the drawing spans {s['span']:.0%} of the frame (examples: ~60–80%) — it may look lost")
    if s["cover"] > 0.56:
        notes.append(f"{s['cover']:.0%} of the frame is painted (examples: ~15–53%) — leave more air")
    elif s["cover"] < 0.12:
        notes.append(f"only {s['cover']:.0%} of the frame is painted (examples: 15–53%, ~12% for stroke images) "
                     "— check it still reads at 160px")
    return notes


if __name__ == "__main__":
    sys.exit(main())
