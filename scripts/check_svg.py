#!/usr/bin/env python3
"""Lint a soft-geometric illustration against the style's file and drawing rules.

Usage:
    python3 check_svg.py FILE.svg [MORE.svg ...]

Prints one report per file. ERROR = breaks a hard rule of the style (fix it).
WARN = probably off-style (fix it or be able to say why it is intentional).
INFO = facts worth knowing (decimals, overflow, custom family).
Exit code is 1 when any file has an ERROR. Standard library only.
"""
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

SVG_NS = "http://www.w3.org/2000/svg"
INK, WHITE, NEUTRAL = "#191B21", "#FFFFFF", "#C9CDD6"
FAMILIES = {
    "blue": {"accent": "#8FAEE0", "light": "#EAF1FA", "pastel": "#D5E2F6"},
    "green": {"accent": "#7FBF97", "light": "#E9F4EC", "pastel": "#D2EAD9"},
    "pink": {"accent": "#E79CB0", "light": "#FAECF0", "pastel": "#F6DAE1"},
    "yellow": {"accent": "#DDBF4F", "light": "#FAF4DD", "pastel": "#F5EABB"},
    "lilac": {"accent": "#B3A0E2", "light": "#F1EDFA", "pastel": "#E4D9F6"},
}
ACCENT_TO_FAMILY = {f["accent"]: name for name, f in FAMILIES.items()}
LIGHT_TO_FAMILY = {f["light"]: name for name, f in FAMILIES.items()}
PASTEL_TO_FAMILY = {f["pastel"]: name for name, f in FAMILIES.items()}

DRAWABLE = {"rect", "circle", "ellipse", "path", "line", "polyline", "polygon", "text", "use"}
CONTAINERS = {"svg", "g", "defs", "symbol"}
FORBIDDEN = {
    "linearGradient": "gradients are not part of the style",
    "radialGradient": "gradients are not part of the style",
    "filter": "no filters, blurs or shadows",
    "mask": "no masks",
    "pattern": "no <pattern>: repeat with <defs> + <use>",
    "image": "no embedded images",
    "foreignObject": "no foreignObject",
    "script": "no JavaScript (the file is often loaded through <img>)",
    "title": "no <title>: the page carries the alt text",
    "desc": "no <desc>: the page carries the alt text",
    "a": "no links",
    "marker": "no markers",
}
INHERITED = ("fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin",
             "font-family", "font-size", "font-weight", "letter-spacing")
GEOMETRY_ATTRS = {"id", "class", "href", "pathLength", "x", "y", "width", "height", "rx", "ry",
                  "cx", "cy", "r", "d", "x1", "y1", "x2", "y2", "points", "transform"}
APPEARANCE_ATTRS = {"fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin",
                    "opacity", "font-family", "font-size", "font-weight", "letter-spacing"}
ARGS_PER_CMD = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7, "z": 0}
NUM_RE = r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
PATH_TOKEN_RE = re.compile(r"[MmZzLlHhVvCcSsQqTtAa]|" + NUM_RE)
SHORT_TEXT_RE = re.compile(r"^[0-9.,:+%/#×x−\-–]{1,6}$")


def local(tag):
    return tag.split("}", 1)[1] if "}" in tag else tag


def attr(el, name):
    if name == "href":
        return el.get("href") or el.get("{http://www.w3.org/1999/xlink}href")
    return el.get(name)


def num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def subpaths(d):
    """Return a list of (segment_count, closed, curved) for each subpath of a path's d."""
    tokens = PATH_TOKEN_RE.findall(d or "")
    result, segs, closed, curved, cmd, i = [], 0, False, False, None, 0
    started = False
    while i < len(tokens):
        tok = tokens[i]
        if tok.isalpha():
            cmd = tok
            i += 1
            low = cmd.lower()
            if low == "z":
                closed = True
                continue
            if low == "m":
                if started:
                    result.append((segs, closed, curved))
                segs, closed, curved, started = 0, False, False, True
                # first pair is the moveto, extra pairs are implicit linetos
                i += 2
                while i + 1 < len(tokens) and not tokens[i].isalpha():
                    segs += 1
                    i += 2
                continue
        if cmd is None:
            break
        n = ARGS_PER_CMD[cmd.lower()]
        count = 0
        while i < len(tokens) and not tokens[i].isalpha():
            i += 1
            count += 1
        segs += max(1, count // n) if n else 0
        if cmd.lower() in "csqta":
            curved = True
    if started:
        result.append((segs, closed, curved))
    return result


def path_points(d, samples=12):
    """Absolute points along a path: vertices, plus curves sampled (arcs by their end points).
    Enough to find how close a drawn path comes to the frame's edges."""
    toks = PATH_TOKEN_RE.findall(d or "")
    pts, i, cmd = [], 0, None
    cx = cy = sx = sy = 0.0
    last_c = last_q = None  # previous control points, for S and T reflections

    def cubic(p0, p1, p2, p3):
        for k in range(1, samples + 1):
            t = k / samples
            u = 1 - t
            pts.append(tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * e
                             for a, b, c, e in zip(p0, p1, p2, p3)))

    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                cx, cy, last_c, last_q = sx, sy, None, None
                continue
        if cmd is None:
            break
        low = cmd.lower()
        n = ARGS_PER_CMD[low]
        if i + n > len(toks) or any(t.isalpha() for t in toks[i:i + n]):
            break  # malformed: stop rather than guess
        v = [float(t) for t in toks[i:i + n]]
        i += n
        ox, oy = (cx, cy) if cmd.islower() else (0.0, 0.0)
        prev_c, prev_q, last_c, last_q = last_c, last_q, None, None
        if low == "m":
            cx, cy = ox + v[0], oy + v[1]
            sx, sy = cx, cy
            pts.append((cx, cy))
            cmd = "l" if cmd == "m" else "L"  # extra pairs are implicit linetos
        elif low == "l":
            cx, cy = ox + v[0], oy + v[1]
            pts.append((cx, cy))
        elif low == "h":
            cx = (cx if cmd == "h" else 0.0) + v[0]
            pts.append((cx, cy))
        elif low == "v":
            cy = (cy if cmd == "v" else 0.0) + v[0]
            pts.append((cx, cy))
        elif low in "cs":
            if low == "c":
                p1, rest = (ox + v[0], oy + v[1]), v[2:]
            else:
                p1, rest = ((2 * cx - prev_c[0], 2 * cy - prev_c[1]) if prev_c else (cx, cy)), v
            p2, end = (ox + rest[0], oy + rest[1]), (ox + rest[2], oy + rest[3])
            cubic((cx, cy), p1, p2, end)
            last_c, (cx, cy) = p2, end
        elif low in "qt":
            if low == "q":
                q, end = (ox + v[0], oy + v[1]), (ox + v[2], oy + v[3])
            else:
                q, end = ((2 * cx - prev_q[0], 2 * cy - prev_q[1]) if prev_q else (cx, cy)), (ox + v[0], oy + v[1])
            p0 = (cx, cy)
            cubic(p0, tuple(a + 2 / 3 * (b - a) for a, b in zip(p0, q)),
                  tuple(e + 2 / 3 * (b - e) for e, b in zip(end, q)), end)
            last_q, (cx, cy) = q, end
        elif low == "a":
            cx, cy = ox + v[5], oy + v[6]
            pts.append((cx, cy))
    return pts


class Report:
    def __init__(self, path):
        self.path = path
        self.items = Counter()
        self.order = []

    def add(self, level, msg):
        key = (level, msg)
        if key not in self.items:
            self.order.append(key)
        self.items[key] += 1

    def has_errors(self):
        return any(level == "ERROR" for level, _ in self.items)


def color_ok(value):
    return bool(re.fullmatch(r"#[0-9A-F]{6}", value))


def check(path):
    rep = Report(path)
    raw = open(path, encoding="utf-8").read()
    size = len(raw.encode("utf-8"))
    facts = {"size": size}

    if raw.strip().count("\n"):
        rep.add("ERROR", "file is not a single line (hand-minify: no line breaks, no indentation)")
    if "<!--" in raw:
        rep.add("ERROR", "remove comments")
    if raw.lstrip().startswith("<?xml"):
        rep.add("WARN", "drop the <?xml …?> declaration; the file starts with <svg")

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        rep.add("ERROR", f"not well-formed XML: {exc}")
        return rep, facts

    if root.tag != f"{{{SVG_NS}}}svg":
        rep.add("ERROR", 'root must be <svg xmlns="http://www.w3.org/2000/svg">')
    if root.get("viewBox") != "0 0 400 400":
        rep.add("ERROR", f'viewBox must be "0 0 400 400" (got {root.get("viewBox")!r})')
    if root.get("role") != "img":
        rep.add("ERROR", 'add role="img" on the root')
    for a in ("width", "height"):
        if root.get(a) is not None:
            rep.add("ERROR", f"remove {a} from the root: the container sizes the image")

    ids = {el.get("id"): el for el in root.iter() if el.get("id")}

    # ---- background detection -------------------------------------------------
    children = list(root)
    first_drawable = next((c for c in children if local(c.tag) in DRAWABLE), None)
    bg_el = None
    if first_drawable is not None and local(first_drawable.tag) == "rect":
        fd = first_drawable
        if (num(fd.get("width")) >= 400 and num(fd.get("height")) >= 400
                and num(fd.get("x")) <= 0 and num(fd.get("y")) <= 0):
            bg_el = fd
            if fd.get("rx") or fd.get("ry"):
                rep.add("ERROR", "the background rect must not be rounded (the container rounds corners)")
    facts["background"] = (bg_el.get("fill") if bg_el is not None else "transparent")
    if bg_el is None:
        rep.add("WARN", 'no background: the first element should be <rect width="400" height="400" '
                        'fill="<family light tone>"/> (leave it out only if the user asked for a transparent file)')

    # ---- colors ----------------------------------------------------------------
    accents = Counter()
    light_used = set()

    def check_color(value, where, is_bg=False):
        v = value.strip()
        if v in ("none",):
            return
        if not color_ok(v):
            if re.fullmatch(r"#[0-9a-fA-F]{6}", v):
                rep.add("ERROR", f"write colors as uppercase 6-digit hex ({v} → {v.upper()})")
                v = v.upper()
            else:
                rep.add("ERROR", f"color {v!r} in {where}: only uppercase 6-digit hex, no names, rgb() or currentColor")
                return
        if v in (INK, WHITE, NEUTRAL):
            if is_bg:
                rep.add("ERROR", f"background {v} is not a light family tint")
            return
        if v in ("#000000", "#111111", "#222222", "#333333"):
            rep.add("ERROR", f"{v}: no pure black or random greys — ink is {INK}")
            return
        if is_bg:
            light_used.add(v)
            if v in LIGHT_TO_FAMILY:
                return
            if v in PASTEL_TO_FAMILY:
                rep.add("WARN", f"background {v} is the pastel (frame) tone; the background is the light tone of the family")
                return
            rep.add("INFO", f"background {v} is not a known family light tone (custom family?)")
            return
        if v in LIGHT_TO_FAMILY or v in PASTEL_TO_FAMILY:
            rep.add("ERROR", f"{v} is a background/pastel tone used inside the drawing — shapes would vanish into the background")
            return
        accents[v] += 1

    for el in root.iter():
        tag = local(el.tag)
        for a in ("fill", "stroke", "stop-color", "color"):
            if el.get(a) is not None:
                check_color(el.get(a), f"<{tag} {a}>", is_bg=(el is bg_el and a == "fill"))
        if tag == "style" and el.text:
            css = el.text
            for c in re.findall(r"#[0-9A-Fa-f]{3,8}\b", css):
                check_color(c, "<style>")
            if re.search(r"rgba?\(|hsla?\(", css):
                rep.add("ERROR", "no rgb()/hsl() colors in <style>")
            for prop, val in re.findall(r"(fill|stroke)\s*:\s*([a-zA-Z]+)", css):
                if val.lower() != "none":
                    rep.add("ERROR", f"named color {val!r} in <style>")

    if len(accents) > 1:
        rep.add("ERROR", "more than one accent color: " + ", ".join(sorted(accents)) +
                " — one family per illustration (use ink, white or #C9CDD6 to tell things apart)")
    accent = next(iter(accents), None)
    family = ACCENT_TO_FAMILY.get(accent) if accent else None
    if accent and not family:
        rep.add("INFO", f"custom accent {accent}: check it was derived as in references/palette.md")
    if not accent:
        rep.add("WARN", "no accent color: the style is ink + white + one family accent")
    facts["accent"] = accent
    facts["family"] = family or ("custom" if accent else None)
    for lt in light_used:
        lf = LIGHT_TO_FAMILY.get(lt)
        if lf and family and lf != family:
            rep.add("ERROR", f"background {lt} belongs to the {lf} family but the accent is {family}")

    # ---- elements --------------------------------------------------------------
    raw_count = 0
    effective_count = 0
    pills = []
    texts = []
    animated_classes = set()
    style_text = "".join((el.text or "") for el in root.iter() if local(el.tag) == "style")
    if style_text:
        animated_classes = set(re.findall(r"\.([A-Za-z_][\w-]*)\s*\{[^}]*animation", style_text))

    animated = []

    def check_shape(el, eff, in_use=False):
        """in_use: el is drawn through a <use>; its size is checked, not its position."""
        tag = local(el.tag)
        fill = eff.get("fill")
        stroke = eff.get("stroke")
        has_stroke = stroke not in (None, "none")
        sw = num(eff.get("stroke-width"), 1.0)
        if set((el.get("class") or "").split()) & animated_classes:
            animated.append(stroke)

        if el.get("style"):
            rep.add("WARN", "inline style= attributes: use presentation attributes instead")
        for bad in ("filter", "mask"):
            if el.get(bad):
                rep.add("ERROR", f"{bad}= attribute is not allowed")
        if el.get("clip-path"):
            rep.add("WARN", "clip-path: avoid clipping, let shapes overflow the frame instead")
        for a in ("fill-opacity", "stroke-opacity"):
            if el.get(a):
                rep.add("ERROR", f"{a}: the only transparency allowed is opacity=\".55\" on a white halo")
        if el.get("stroke-dasharray") and not (set((el.get("class") or "").split()) & animated_classes):
            rep.add("WARN", "stroke-dasharray outside the animation recipe: dashed lines are not part of the style")
        tr = el.get("transform") or ""
        if re.search(r"rotate|skew|matrix", tr):
            rep.add("WARN", f"transform {tr!r}: no rotation/skew/perspective; draw shapes axis-aligned")

        if tag == "text":
            content = "".join(el.itertext()).strip()
            texts.append(content)
            if not SHORT_TEXT_RE.match(content):
                rep.add("ERROR", f"readable text {content!r}: only a giant number or short symbol is allowed")
            if "system-ui" not in (eff.get("font-family") or ""):
                rep.add("WARN", "text font-family must be the system stack (no external fonts)")
            if (eff.get("font-weight") or "") != "700":
                rep.add("WARN", 'giant number should be font-weight="700"')
            if num(eff.get("font-size"), 16) < 60:
                rep.add("WARN", "text is only for one very large number (~100–110); small text is not part of the style")
            if fill != INK:
                rep.add("WARN", f"the giant number is drawn in ink {INK}")
            return

        if fill is None and tag not in ("line",):
            if tag == "path":
                if any(segs >= 2 or closed or curved for segs, closed, curved in subpaths(el.get("d"))):
                    rep.add("ERROR", 'path without fill renders a black area: add fill="none" (or a palette fill)')
            elif tag != "polyline" or not has_stroke:
                rep.add("ERROR", f"<{tag}> has no fill and would render pure black")
        if tag == "polyline" and fill is None:
            rep.add("ERROR", 'polyline without fill renders a black area: add fill="none"')

        op = el.get("opacity")
        if op is not None:
            if num(op) != 0.55:
                rep.add("ERROR", f'opacity="{op}": the only transparency allowed is opacity=".55"')
            elif fill != WHITE:
                rep.add("ERROR", "opacity=.55 is reserved for a white halo shape")

        if has_stroke:
            if sw < 3.5:
                rep.add("ERROR", f"stroke-width {sw:g} < 3.5: too thin to survive at 160px")
            filled = fill not in (None, "none")
            if tag == "circle":
                if filled and fill != WHITE:
                    rep.add("WARN", "a stroked circle is only used as the start point (white fill, ink stroke 7)")
            elif filled:
                rep.add("ERROR", f"outline around a filled <{tag}>: no decorative contours")
            if tag in ("path", "line", "polyline", "polygon"):
                if eff.get("stroke-linecap") != "round":
                    rep.add("ERROR", f'stroked <{tag}> needs stroke-linecap="round"')
                sp = subpaths(el.get("d")) if tag == "path" else [(2, False, False)]
                if tag == "line":
                    sp = [(1, False, False)]
                if any(segs >= 2 or (closed and segs >= 1) for segs, closed, _ in sp):
                    if eff.get("stroke-linejoin") != "round":
                        rep.add("ERROR", f'stroked <{tag}> with corners needs stroke-linejoin="round"')

        if tag in ("path", "line", "polyline", "polygon") and not in_use:
            if tag == "path":
                pts = path_points(el.get("d"))
            elif tag == "line":
                pts = [(num(el.get("x1")), num(el.get("y1"))), (num(el.get("x2")), num(el.get("y2")))]
            else:
                vals = [float(n) for n in re.findall(NUM_RE, el.get("points") or "")]
                pts = list(zip(vals[::2], vals[1::2]))
            if pts:
                pad = sw / 2 if has_stroke else 0
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                edge_check(min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad,
                           f"<{tag}> starting at {pts[0][0]:g},{pts[0][1]:g}")

        if tag == "rect" and el is not bg_el:
            w, h = num(el.get("width")), num(el.get("height"))
            rx = num(el.get("rx"), num(el.get("ry")))
            m = min(w, h)
            if w >= 400 and h >= 400:
                rep.add("WARN", "full-frame rect that is not the first element")
            if rx <= 0:
                rep.add("ERROR", f"rect {w:g}×{h:g} has no rx: every rect is rounded")
                if m < 11:
                    rep.add("ERROR", f"rect {w:g}×{h:g} thinner than 11")
            elif rx >= m / 2 - 0.01:
                if abs(rx - m / 2) > 0.01:
                    rep.add("WARN", f"pill {w:g}×{h:g}: write rx={m/2:g} (= height/2), not {rx:g}")
                if m < 11:
                    rep.add("ERROR", f"pill {w:g}×{h:g} is thinner than 11: unreadable at 160px")
                if w >= h and h <= 20 and not in_use:  # text-sized pills only, not list containers or motifs
                    pills.append((num(el.get("x")), num(el.get("y")), w, h))
            else:
                if m < 11:
                    rep.add("ERROR", f"rect {w:g}×{h:g} thinner than 11")
                if rx < min(10, 0.18 * m):
                    rep.add("WARN", f"block {w:g}×{h:g} rx={rx:g}: too sharp, aim for rx ≈ 20–25% of the short side, capped at 14")
                elif rx > 14:
                    if m >= 120 and rx <= 0.15 * m + 0.5:
                        rep.add("INFO", f"large object {w:g}×{h:g} with rx={rx:g}, above the block cap of 14: fine for a frame "
                                        "(phone, window) that would read as a card otherwise")
                    elif m >= 120:
                        rep.add("WARN", f"large object {w:g}×{h:g} rx={rx:g}: keep a frame radius ≤ ~15% of the short side ({0.15 * m:.0f})")
                    else:
                        rep.add("WARN", f"block {w:g}×{h:g} rx={rx:g}: blocks cap at rx=14 (beyond, make it a pill)")
            if el.get("ry") and el.get("ry") != el.get("rx"):
                rep.add("WARN", "drop ry: corners are circular (rx only)")
            if not in_use:
                edge_check(num(el.get("x")), num(el.get("y")), num(el.get("x")) + w, num(el.get("y")) + h,
                           f"rect at {el.get('x')},{el.get('y')}")

        if tag == "circle":
            r = num(el.get("r"))
            if r < 3.5:
                rep.add("ERROR", f"circle r={r:g} < 3.5: disappears at 160px")
            cx, cy = num(el.get("cx")), num(el.get("cy"))
            pad = sw / 2 if has_stroke else 0
            if not in_use:
                edge_check(cx - r - pad, cy - r - pad, cx + r + pad, cy + r + pad, f"circle at {cx:g},{cy:g}")

        if tag == "ellipse":
            rep.add("WARN", "ellipse: the style uses circles; an ellipse often reads as perspective")

    overflow = [0]

    def edge_check(x0, y0, x1, y1, label):
        if x1 <= 0 or y1 <= 0 or x0 >= 400 or y0 >= 400:
            rep.add("WARN", f"{label} is entirely outside the frame")
            return
        crosses = x0 < 0 or y0 < 0 or x1 > 400 or y1 > 400
        if crosses:
            overflow[0] += 1
            return
        near = min(x0, y0, 400 - x1, 400 - y1)
        if near < 6:
            rep.add("WARN", f"{label} sits {near:g}px from the edge: keep ≥ 6px (rounded container corners) or overflow on purpose")
        elif near < 20:
            rep.add("WARN", f"{label} sits {near:g}px from the edge, inside the 20px margin: pull it in to ≥ 20 or let it overflow on purpose")

    def walk(el, inherited, in_defs=False):
        nonlocal raw_count, effective_count
        tag = local(el.tag)
        if tag in FORBIDDEN or tag.startswith("fe"):
            rep.add("ERROR", f"<{tag}>: {FORBIDDEN.get(tag, 'no filter effects')}")
            return
        if tag == "clipPath":
            rep.add("WARN", "<clipPath>: avoid clipping, let shapes overflow the frame instead")
            return
        if tag not in DRAWABLE | CONTAINERS | {"style", "tspan"}:
            rep.add("WARN", f"unexpected element <{tag}>")
        eff = dict(inherited)
        for a in INHERITED:
            if el.get(a) is not None:
                eff[a] = el.get(a)
        if tag in ("defs", "symbol"):
            return  # not rendered by itself: checked through the <use> that renders it
        if tag in CONTAINERS and el is not root:
            if el.get("opacity") is not None:
                rep.add("ERROR", "opacity on a group: only a single white halo shape may be translucent")
        prev_href = None
        for child in el:
            ctag = local(child.tag)
            if ctag in DRAWABLE:
                raw_count += 1
                href = attr(child, "href") if ctag == "use" else None
                if not (ctag == "use" and href == prev_href):
                    effective_count += 1
                prev_href = href
            else:
                prev_href = None
            walk(child, eff, in_defs)
        if tag == "use":
            href = attr(el, "href")
            if el.get("{http://www.w3.org/1999/xlink}href"):
                rep.add("WARN", "use href=, not xlink:href")
            if not href or not href.startswith("#"):
                rep.add("ERROR", f"external reference {href!r}: everything must be inline")
                return
            ref = ids.get(href[1:])
            if ref is None:
                rep.add("ERROR", f"<use> points to missing id {href}")
                return

            def check_ref(node, inh):  # the referenced shape, or every shape of a referenced group
                node_eff = dict(inh)
                for a in INHERITED:
                    if node.get(a) is not None:
                        node_eff[a] = node.get(a)
                ntag = local(node.tag)
                if ntag in CONTAINERS:
                    for ch in node:
                        check_ref(ch, node_eff)
                elif ntag in DRAWABLE and ntag != "use":
                    check_shape(node, node_eff, in_use=True)

            check_ref(ref, eff)
            return
        if tag in DRAWABLE:
            check_shape(el, eff)
        # attribute order: geometry before appearance
        names = [local(k) for k in el.attrib]
        seen_app = False
        for n in names:
            if n in APPEARANCE_ATTRS:
                seen_app = True
            elif n in GEOMETRY_ATTRS and seen_app and n not in ("id", "class"):
                rep.add("WARN", "attribute order: geometry first, then appearance (x y width height rx fill …)")
                break

    walk(root, {})
    if bg_el is not None:  # the background is the ground, not part of the drawing's budget
        raw_count -= 1
        effective_count -= 1

    # defs content: still lint colors/attributes shape-independently (done in color pass)
    for el in root.iter():
        if local(el.tag) == "use" and attr(el, "href"):
            pass

    # ---- style / animation -----------------------------------------------------
    if style_text:
        if re.search(r"@import|@font-face|url\(", style_text):
            rep.add("ERROR", "no @import, @font-face or url() in <style>")
        if "animation" not in style_text:
            rep.add("WARN", "<style> without animation: use presentation attributes instead")
        else:
            facts["animated"] = True
            if "prefers-reduced-motion" not in style_text:
                rep.add("ERROR", "animation without the @media (prefers-reduced-motion:reduce) block")
            if "7s" not in style_text or "cubic-bezier(.6,0,.2,1)" not in style_text or "alternate" not in style_text:
                rep.add("WARN", "animation differs from the recipe (7s, cubic-bezier(.6,0,.2,1), infinite alternate)")
            if re.search(r"rotate|scale|opacity|fill\s*:|stroke\s*:", style_text.split("@keyframes", 1)[-1]):
                rep.add("WARN", "keyframes should only move stroke-dashoffset (no rotation, bounce, blink or color change)")
            for el in root.iter():
                if set((el.get("class") or "").split()) & animated_classes and el.get("pathLength") != "1":
                    rep.add("WARN", 'animated path should carry pathLength="1"')
            if len(animated) > 1:
                rep.add("WARN", f"{len(animated)} animated elements: animate one path, the one that carries the meaning "
                                "(draw the other branches static in white or accent)")
            if any(s != INK for s in animated):
                rep.add("WARN", f"the animated path is the ink anomaly: stroke it in {INK}")

    # ---- text count ------------------------------------------------------------
    if len(texts) > 1:
        rep.add("WARN", f"{len(texts)} text elements: at most one giant number per illustration")

    # ---- pill rhythm -----------------------------------------------------------
    by_line = {}
    for x, y, w, h in pills:
        by_line.setdefault((y, h), []).append((x, w))
    for (y, h), row in by_line.items():
        row.sort()
        for (xa, wa), (xb, wb) in zip(row, row[1:]):
            if wa == wb and xb - (xa + wa) < 40:
                rep.add("WARN", f"two neighbouring pills on y={y:g} share the length {wa:g}: vary lengths like real text")
    by_col = {}
    for x, y, w, h in pills:
        by_col.setdefault((x, h), []).append((y, w))
    for (x, h), col in by_col.items():
        col.sort()
        for (ya, wa), (yb, wb) in zip(col, col[1:]):
            if wa == wb and yb - ya <= 3 * h:
                rep.add("WARN", f"two stacked pills at x={x:g} share the length {wa:g}: vary lengths like real text")

    # ---- numbers ---------------------------------------------------------------
    decimals, long_decimals = 0, 0
    for el in root.iter():
        for a in ("x", "y", "width", "height", "cx", "cy", "x1", "y1", "x2", "y2"):
            v = el.get(a)
            if v and "." in v:
                decimals += 1
                if len(v.split(".", 1)[1]) > 1:
                    long_decimals += 1
        for a in ("d", "points"):
            for n in re.findall(NUM_RE, el.get(a) or ""):
                if "." in n:
                    decimals += 1
                    if len(n.split(".", 1)[1].rstrip("0")) > 1:
                        long_decimals += 1
    if long_decimals:
        rep.add("WARN", f"{long_decimals} values with more than one decimal: round to integers (one decimal at most for computed series)")
    elif decimals:
        rep.add("INFO", f"{decimals} values with one decimal (fine for computed series, otherwise prefer integers)")

    # ---- budget ----------------------------------------------------------------
    facts["primitives"] = effective_count
    facts["raw_primitives"] = raw_count
    if size > 3000:
        rep.add("WARN", f"{size} bytes > 3000: the composition is probably too busy (target 0.9–2.7 KB)")
    elif size < 700:
        rep.add("WARN", f"{size} bytes: probably too sparse (target 0.9–2.7 KB)")
    # budget bands (SKILL.md §6): 8–40 is the norm, 6–7 and 41–45 need a reason, outside is off-style
    if effective_count > 45:
        rep.add("WARN", f"{effective_count} primitives > 45: too chatty, remove elements or repeat with <use>")
    elif effective_count > 40:
        rep.add("INFO", f"{effective_count} primitives, above the usual 8–40: check every element earns its place")
    elif effective_count < 6:
        rep.add("WARN", f"{effective_count} primitives < 6: too sparse to read as an object")
    elif effective_count < 8:
        rep.add("INFO", f"{effective_count} primitives, below the usual 8–40: fine only if one strong gesture "
                        "carries the image (route-map has 6)")
    if overflow[0]:
        rep.add("INFO", f"{overflow[0]} shape(s) overflow the frame (fine if it is the deliberate 'it continues' effect)")

    return rep, facts


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    failed = False
    for path in argv:
        rep, facts = check(path)
        fam = facts.get("family") or "none"
        acc = facts.get("accent") or "—"
        head = (f"{path} — family: {fam} ({acc}) · {facts['size']} B · "
                f"{facts.get('primitives', '?')} primitives")
        if facts.get("raw_primitives") and facts.get("raw_primitives") != facts.get("primitives"):
            head += f" ({facts['raw_primitives']} with <use> repeats)"
        head += f" · background: {facts.get('background', '?')}"
        if facts.get("animated"):
            head += " · animated"
        print(head)
        levels = {"ERROR": 0, "WARN": 1, "INFO": 2}
        for level, msg in sorted(rep.order, key=lambda k: levels[k[0]]):
            n = rep.items[(level, msg)]
            print(f"  {level:<5}  {msg}" + (f"  (×{n})" if n > 1 else ""))
        errors = sum(1 for (l, _) in rep.items if l == "ERROR")
        warns = sum(1 for (l, _) in rep.items if l == "WARN")
        print(f"  → {'FAIL' if errors else 'OK'} ({errors} error(s), {warns} warning(s))\n")
        failed |= rep.has_errors()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
