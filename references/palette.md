# Palette

The three inks, the five families and the dosage rules are in `SKILL.md` §Palette. This file holds what you need less often: where the background tone comes from, how to derive a new family, and the measured proportions of each example.

## The background tone

The **light background** is the family's pastel mixed 50% with white. It is the colour the illustration was tuned on, and it ships **inside the SVG**: the first element is always `<rect width="400" height="400" fill="<light>"/>` — never the pastel, never rounded. Leave it out only when the user explicitly asks for a transparent file. The pastel itself only ever appears outside the SVG, as an optional frame around it.

Which family to use is settled in `SKILL.md` step 4.

## A new family (peach, sand, mint…)

Start from a soft light pastel, then derive the accent in the same hue with moderate saturation, ~35–45% lower relative luminance. `scripts/derive_family.py` does the arithmetic:

```bash
python3 <skill>/scripts/derive_family.py "#FADBC8"                # peach pastel → accent ≈ #EB9F71
python3 <skill>/scripts/derive_family.py --from-accent "#E7A27C"  # the other way round
python3 <skill>/scripts/derive_family.py "#F5EABB" --drop 0.35    # yellows: smaller drop, or they turn mustard
```

It reproduces the official families within a few units per channel (yellow needs `--drop 0.35`). Always check a new family on its light background with `preview.py`: the accent must read clearly against the light tone, and white must still stand out from the light tone. To make the linter recognise it, add its three tones to `FAMILIES` at the top of `scripts/check_svg.py`; otherwise it reports a custom family (INFO), which is fine.

## Measured proportions of the examples

Measured by `preview.py --all-stats` on the light background at 400px. *span* = bounding box of the drawing as a share of the frame; *cover* = painted pixels as a share of the frame; colour shares are of the painted area (the neutral column includes a few percent of anti-aliasing noise).

| Example | Family | span | cover | accent | white | ink |
|---|---|---|---|---|---|---|
| knit | blue | 97% (full-frame pattern) | 38% | 63% | 21% | 11% |
| segmented-names | blue | 76% | 53% | 10% | 59% | 24% |
| changelog | green | 64% | 17% | 35% | 36% | 28% |
| week | green | 68% | 34% | 29% | 48% | 22% |
| annotated-button | pink | 67% | 18% | 14% | 55% | 30% |
| route-map | yellow | 71% | 35% | 49% | 41% | 9% |
| 3d-print | yellow | 63% | 23% | 66% | 24% | 10% |
| token-pipelines | blue | 68% | 15% (carried by strokes) | 45% | 33% | 21% |
| feature-flags | lilac | 65% | 20% | 35% | 50% | 14% |

What holds across the series: ink stays between ~9% and ~30% of the painted area; the drawing spans ~60–80% of the frame (unless it is a full-frame pattern); the painted area itself is only 15–53% of the frame — there is always air (an image carried by strokes may go down to ~12%). Accent and white trade places freely depending on the metaphor (white-heavy interfaces, accent-heavy objects). Compare a new illustration against these rows rather than against a single target number; `preview.py` prints a note when the new one falls outside them.
