# Shape grammar

The style rests on a small catalogue of bricks, always sized the same way. Reach for these before inventing anything; if you need a new size, derive it from the nearest one (same radius ratio, same stroke family).

## Contents

1. Pills — the "text" of the illustration
2. Blocks — rounded rectangles
3. Circles and rings
4. Strokes
5. Free forms (one per illustration at most)
6. Grid, margins and rhythm
7. Ready-made snippets
8. Computing a series

---

## 1. Pills — the "text" of the illustration

A pill is a rect with `rx = height / 2`.

| Height | `rx` | Use |
|---|---|---|
| 11 | 5.5 | Thin stacked layers, high density |
| 12 | 6 | Rail, thin horizon line |
| 16 | 8 | Labels, captions, annotation labels |
| 18 | 9 | Text lines in a list or a field; plinth / base |
| 20 | 10 | Main label inside a component |
| 34 | 17 | Isolated badge / tag |
| 66 | 33 | Pill container (list row, field) |
| 84 | 42 | Featured "button" component |

**Lengths**: always varied, never two neighbouring pills of the same length. They range from 44 to 180; alternate long / short to fake real text (`150+70`, `96+120`, `180+44`, `120+84`).

**A line of text** = often **2 pills side by side** (10px gap) in different colours: white + accent, ink + accent, or ink + neutral. The coloured one is the "important word" in the sentence.

**A label** = 2 stacked pills (ink above, accent below, different lengths), 8px apart (`y=44` then `y=68` for h=16).

## 2. Blocks — rounded rectangles

| Size | `rx` | Use |
|---|---|---|
| 36×36 | 10 | Icon / thumbnail inside a component |
| 56×54 | 12 | Object body (tool head) |
| 60×56 to 60×150 | 14 | Calendar cells, tiles, column headers |

Rule: **`rx` ≈ 20–25% of the short side**, capped at 14 for blocks (beyond, it becomes a pill).

**Large frames** (a phone screen, a window — short side over ~120) are not in the catalogue. With rx=14 they read as a card; a radius up to ~15% of the short side (e.g. 36 for a 260-wide phone) is acceptable when the object needs it. The linter reports it as INFO, not as a problem.

## 3. Circles and rings

| Shape | Construction | Use |
|---|---|---|
| List bullet | `r=15`, accent or ink | Bullet in front of a line |
| "Added" bullet | `r=15` accent + cross `M x y-7 v14 M x-7 y h14`, ink, `stroke-width=4` | "Added" state |
| "Changed" bullet | `r=15` ink + `r=5` white centred | "Changed" state |
| Anchor point | `r=9` ink + `r=3.5` white centred | End of an annotation line |
| Row dot | `r=19` (ink, white or accent) | Start of an h=66 pill list row |
| Start / end | `r=13`; start = white with ink outline `stroke-width=7`, end = solid ink | Ends of a route |

The **ring** (solid disc + small centred white disc, ratio ~1/3) is a signature: it replaces any "state" or "point" icon — including check marks, which are never drawn. Accent ring = done / passed, white disc = empty / pending, ink ring = the one state that matters.

## 4. Strokes

| Width | Use |
|---|---|
| 3.5 | Thin separators (slash `/`: `l-8 26`, 8px shift for 26px height) |
| 4 | Annotation lines, icon crosses |
| 7 | Outline of a start point; several parallel flows (secondary lines, in white or accent) |
| 9 | Main route (road, curve, flow) |
| 11 | Thick graphic motif (chevrons, stitches) |

Always `stroke-linecap="round"`, plus `stroke-linejoin="round"` as soon as there is a corner. Open stroked paths get `fill="none"`. Annotation lines are **strictly vertical or horizontal**. An organic route = wide, supple Bézier curves, never a nervous zigzag.

## 5. Free forms (one per illustration at most)

- **Organic blob**: closed contour in `c`/`s`, plump, no bumps. A solid white blob + its white halo at `opacity=".55"`, a bit larger and offset (route-map: halo `M30 96c40-50 120-64 170-30s40 110-20 132-190-40-150-102Z`, blob `M84 112c26-28 72-34 98-14s20 62-14 74-108-26-84-60Z`).
- **Sawtooth profile** (relief, chart): closed `l` polyline, accent, sitting on the bottom (`M24 372V330l44-26 40 18 52-50 46 34 40-22 54 12 44-40 32 22v94Z`). Its angles are the subject's, so they stay sharp.
- **Functional triangle**: only if the real object demands it (a nozzle tip: `l-16 -26h32z`).

## 6. Grid, margins and rhythm

Margins (20–46px), steps (15, 44, 50, 70, 84), overflow and imbalance are in `SKILL.md` §Composition. What it leaves out:

- **One step per series**: pick it and keep it for every row or column of that series.
- **Never 0–6px from an edge**: the container's rounded corners cut in there. The linter warns about it, and about anything inside the 20px margin that does not overflow on purpose.
- **Variation inside the series**: blocks from 56 to 150 tall; all pills of different lengths.
- **Symmetric objects**: when the object is symmetric by nature (the printed vase), break the symmetry with what surrounds it (the off-centre print head).

## 7. Ready-made snippets

Copy, then move. Coordinates are those of the examples.

```xml
<!-- list row: "added" bullet + white text pill + accent word (changelog) -->
<circle cx="50" cy="196" r="15" fill="#7FBF97"/><path d="M50 189v14M43 196h14" stroke="#191B21" stroke-width="4" stroke-linecap="round"/><rect x="84" y="187" width="150" height="18" rx="9" fill="#FFFFFF"/><rect x="244" y="187" width="70" height="18" rx="9" fill="#7FBF97"/>

<!-- "changed" bullet -->
<circle cx="50" cy="296" r="15" fill="#191B21"/><circle cx="50" cy="296" r="5" fill="#FFFFFF"/>

<!-- annotation: anchor ring + vertical line + stacked label (annotated-button) -->
<path d="M116 200V96" stroke="#191B21" stroke-width="4" stroke-linecap="round"/><circle cx="116" cy="200" r="9" fill="#191B21"/><circle cx="116" cy="200" r="3.5" fill="#FFFFFF"/><rect x="40" y="44" width="96" height="16" rx="8" fill="#191B21"/><rect x="40" y="68" width="60" height="16" rx="8" fill="#E79CB0"/>

<!-- pill list row h=66 with row dot and segments split by slashes (segmented-names) -->
<rect x="20" y="38" width="336" height="66" rx="33" fill="#FFFFFF"/><circle cx="53" cy="71" r="19" fill="#191B21"/><rect x="86" y="62" width="54" height="18" rx="9" fill="#191B21"/><path d="M153 58l-8 26" stroke="#191B21" stroke-width="3.5" stroke-linecap="round"/><rect x="158" y="62" width="74" height="18" rx="9" fill="#C9CDD6"/>

<!-- badge -->
<rect x="286" y="62" width="80" height="34" rx="17" fill="#7FBF97"/>

<!-- repeated motif: one def, rows grouped by colour (knit) -->
<defs><path id="s" d="M9 7 25 37 41 7" fill="none" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/></defs><g stroke="#8FAEE0"><use href="#s" x="0" y="2"/><use href="#s" x="50" y="2"/>…</g>

<!-- start and end of a route (route-map) -->
<circle cx="52" cy="232" r="13" fill="#FFFFFF" stroke="#191B21" stroke-width="7"/><circle cx="358" cy="88" r="13" fill="#191B21"/>

<!-- giant number (changelog) -->
<text x="34" y="128" font-family="system-ui, -apple-system, 'Helvetica Neue', Arial, sans-serif" font-size="104" font-weight="700" letter-spacing="-5" fill="#191B21">2.14</text>
```

## 8. Computing a series

Regularity is what survives the reduction to 160px, so compute series instead of eyeballing them. Example — the 15 layers of `3d-print.svg`, a vase profile centred on x=200, 15px step, h=11:

```python
import math
cx, top, step, n = 200, 124, 15, 15
for i in range(n):                      # i=0 is the top layer
    t = i / (n - 1)                     # 0 at the top, 1 at the plate
    w = 44 + 175 * math.sin(0.67 * math.pi * t) ** 1.3          # reproduces the example within 2px
    y = top + i * step
    fill = "#191B21" if i < 2 else "#DDBF4F"                   # anomaly: the last two printed
    print(f'<rect x="{cx - w/2:.1f}" y="{y}" width="{w:.1f}" height="11" rx="5.5" fill="{fill}"/>', end="")
```

Same idea for alternating offsets (`x = 20 if i % 2 == 0 else 44`), column heights, or a pattern grid. Round to integers unless the series is a curve; one decimal at most.
