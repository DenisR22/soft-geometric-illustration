---
name: soft-geometric-illustration
description: Use when the user wants a square SVG illustration, thumbnail, cover, card or tile image for a project, article, case study, feature or portfolio entry, or a new image that must match an existing series of soft, flat, rounded geometric covers — including French requests such as "illustration", "vignette", "cover pour…", "image de carte", "illustration dans ce style", "refais l'illustration de…", "dessine-moi un SVG pour…". Not for logos, icon sets, charts of real data, photos, or when the user asks for another visual style.
---

# Soft geometric illustration

From a subject (a title, a sentence or two of context, maybe a colour family), produce **one square SVG file** whose palette, shapes, stroke weights, density and choice of metaphor follow this style. The file is the only deliverable.

The style looks simple, which is exactly why it is easy to get wrong: a stray thin line, a second accent, a pill with the wrong radius or one element too many and the image no longer belongs to the series. Measure, don't improvise — the examples in `references/examples/` are the ground truth.

Talk to the user in their language; the skill's files are in English.

## What you are drawing for

| Constraint | Value | Consequence |
|---|---|---|
| Format | square | `viewBox="0 0 400 400"` |
| Display size | **150–250px**, i.e. 38–60% of the drawing size | every detail must survive at 40% |
| Background | the family's very light pastel tint, **built into the SVG** | the first element is a full-frame rect in that tint; the drawing is tuned for it, never for pure white or dark |
| Corners | the container often rounds them | nothing important within ~6px of the edges; deliberate overflow is fine |
| Loading | often through `<img>` | no JS, no external font, no links; internal CSS animation works |

## The style in seven rules

1. **One metaphor, one object.** Each image shows a *single thing* that sums up the subject: knitted fabric for a system woven from several brands, a version number over a list for a changelog, an annotated button for a component spec, a week in columns for team rituals. No scenes, no composition of several subjects.
2. **Interface without words.** Text is always replaced by **pills** (rectangles with fully round ends). Interfaces are abstracted to the bone: you recognise a list, a label, a button, a calendar without reading a word.
3. **Three inks, no more.** Ink `#191B21` + white `#FFFFFF` + **one** deep accent from the chosen family. Single exception: neutral grey `#C9CDD6` for an "inactive" state.
4. **White is paper, ink is the event.** White lays down secondary surfaces (text lines, cards, pill backgrounds). Ink is kept for the focal point: **one row, one block, one dark line that breaks the pattern.**
5. **100% geometric and flat.** Rounded rectangles, circles, straight lines or simple curves. No gradient, shadow, decorative outline or effect.
6. **Everything is round.** Generous radius on every rectangle; `stroke-linecap="round"` on every stroke, plus `stroke-linejoin="round"` wherever a stroke has a corner. No sharp angle unless it is functional (the tip of a nozzle).
7. **Readable at 40%.** Everything must survive being shrunk to 160px: pills at least 11px tall, strokes at least 3.5px, regular rhythms.

## Process

### 1. Frame the request

Read the subject and context. Then look around the project: if it already holds illustrations in this style (a covers folder, card images), open a few — they tell you which colours the series uses and where the files live.

Two things must be settled before drawing: the **colour family** and, when the request doesn't impose an image, the **metaphor**. Note which ones the request or the project already answers; you will ask about the rest in one go at step 4. The background is not a question: it is always the family's light tone, built into the SVG — leave it out only if the user explicitly asks for a transparent file.

When the user asks to **redo** an existing illustration, read the current file first, keep its family and path unless told otherwise (and give it the background rect if it lacks one), and work out what is not working before redrawing.

### 2. Recalibrate on the examples — every time

Read `references/shapes.md`, then `references/metaphors.md` — how each example was built, and tested layouts for recurring subjects (one thing shared by many, parallel work, auditing) — before step 3. Then read the SVGs in `references/examples/`, single-line files of about 1–3 KB:

- **10 files or fewer**: read them all.
- **More than 10**: read the core set — `changelog`, `annotated-button`, `week`, `route-map`, `knit` — plus the examples whose catalogue row in `metaphors.md` is closest to your subject.

Your sense of sizes and spacing drifts quickly without them; ten seconds of reading saves an off-style result.

### 3. Find the metaphor

This step makes the quality. Do it explicitly, in writing, before drawing anything:

1. **List 3 concrete objects** the subject *produces* or *handles* — a file, a screen, a list, a physical tool, a fabric, a map… Not concepts: "collaboration" or "quality" have no shape.
2. **Keep the one that draws in primitives** (pills, blocks, circles, strokes). Drop anything needing fine figuration (faces, hands, realistic objects).
3. **Prefer the pun or the clever literal reading** when there is one: a name that evokes weaving → knitted fabric; printed parts → a nozzle laying layers; a route planner → a road and an elevation profile. The pun makes the image memorable, the literal reading makes it understandable; the best do both.
4. **Define the series and the anomaly**: what repeats, and the single element that breaks the series — that element carries the meaning and is drawn in ink.
5. **Describe what will be seen in one factual sentence**, the way an alt text would. If the sentence isn't clear, neither is the metaphor.

Watch for arrangements that read as a letter or a digit at thumbnail size — a connecting path shaped like Z, S or 2, three bars like an E. "No words" includes accidental glyphs.

**Decide or propose**, by what the request contains:

- It imposes an image, or describes the subject (at least a sentence of context: what was done, for whom, how) → choose the metaphor yourself and don't ask about it.
- It gives only a title or a name, or the user asks to see options → keep your 2–3 best directions for step 4.

### 4. Ask once — only what is missing

Ask every open question in **one** go. Don't ask what the request or the project already answers.

- **Which image?** — one option per direction: a 1–5 word label + a one-sentence description of what will be seen; your recommendation first, with "(Recommended)" at the end of its label.
- **Which colour?** — the five families, always in this order, each as its name + hex only: 1. Blue `#8FAEE0` · 2. Green `#7FBF97` · 3. Pink `#E79CB0` · 4. Yellow `#DDBF4F` · 5. Lilac `#B3A0E2`. Ask it plainly: no recommendation, no link to a theme or a content category ("like the other design-system visuals"), no mention of the example illustrations. Colour is a matter of taste for the user, not something to argue from the subject.

The colour is already settled — don't ask — when:

- the request names a family or a colour;
- the user says they have no preference ("any colour", "peu importe", "pas de préférence"): pick the family the project's existing illustrations use least (any family if there are none) and name it in your final message;
- every existing illustration in the project uses the same family: use it.

Existing illustrations in several families don't settle it: ask as above.

How to ask, since `AskUserQuestion` takes at most 4 options and there are 5 colours:

| Missing | How |
|---|---|
| Image only | One `AskUserQuestion` call (header `Metaphor`) |
| Colour only | A numbered list 1–5 in your message, then end your turn and wait for the answer |
| Both | Both in text in one message — the colours numbered 1–5, the image directions lettered A, B, C — so the user can answer "2B"; then end your turn |

If `AskUserQuestion` is unavailable, ask the image question in text too, with the same options. If you cannot ask at all (the user said "just do it", or nobody is there to answer), choose, and say in your final message what you chose and why.

### 5. Sketch in coordinates

Before writing the SVG, write the grid down: margins, step, number of rows/columns, then each element's x, y, width, height and colour. **Compute** series (profiles, offsets, alternations) with arithmetic or a few lines of Python rather than estimating — regular rhythm is what makes the style read at 160px. Use the measurements in `references/shapes.md`; invent a new size only when none fits.

### 6. Write the SVG

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" role="img">…</svg>
```

- `viewBox="0 0 400 400"`, always; **no `width`/`height`** on the root (the container sizes it); `role="img"`; no `<title>` or `<desc>` (the page carries the alt text).
- **Background, always**: the first element is `<rect width="400" height="400" fill="<light tone of the family>"/>` — the light tone, never the pastel, not rounded (the container rounds corners). Every example in `references/examples/` starts this way. Only an explicit request for a transparent file removes it.
- **One line, hand-minified**: no indentation, no comments; attributes ordered geometry → appearance (`x y width height rx fill`, `cx cy r fill`, `d fill stroke stroke-width stroke-linecap stroke-linejoin`).
- Colours in **uppercase 6-digit hex** (`#191B21`, `#FFFFFF`), never names or `rgb()`.
- **Integer** coordinates whenever possible; one decimal only for computed values (a curved profile).
- Paths in **compact relative commands** when natural (`M50 189v14M43 196h14`, `l-8 26`). Give open stroked paths `fill="none"`.
- Repetition: `<defs>` + `<use href="#id">` as soon as a motif repeats more than 4 times; a `<g stroke="…">` carries the shared colour.
- Budget: about **1–2.7 KB** and **8–40 primitives** as `check_svg.py` counts them (a run of `<use>` of one motif counts once). 6–7 only when one strong gesture carries the image (`route-map.svg` has 6); 41–45 only if every element earns its place. The linter warns under 700 B or over 3 KB, and under 6 or over 45 primitives.
- Save it in the **user's project** (never in this skill's own `assets/` folder): `assets/<slug>.svg` by default, the path the user gives, or — if the project already keeps these illustrations in another folder — next to them. The slug is 2–4 words of kebab-case ASCII naming the subject (`pnpm-workspaces`, not the whole title), in the same language as the existing file names; with none to follow, in the user's language without accents.

### 7. Check: lint, then look

Run the preview script (Python 3, standard library only; `<skill>` is this skill's directory):

```bash
python3 <skill>/scripts/preview.py path/to/new.svg --all-stats
```

- It first prints the **lint report** (`check_svg.py`, also runnable alone): palette, radii, stroke widths, pill heights, margins, file format, forbidden elements, budget. Fix every **ERROR**. Fix each **WARN** or be able to say why it is deliberate.
- It then renders a contact sheet — the new image at 400px and at 160px on its light background (plus its first frame and a mid-animation frame if animated), next to examples — and prints where `sheet.png` is. **Open that PNG with your image-reading tool and actually look at it.**
- Finally it prints measurements (span, cover, colour shares) for the new image and, with `--all-stats`, for every example: compare your row with theirs.
- To compare variants, write each draft to its own file and pass the others as examples: `--examples draft-b.svg,draft-c.svg,week`. Keep drafts out of the user's project (a temporary or scratch folder): only the final file lands there.
- Ask yourself, looking at the 160px tile: Is every element still legible? Is there exactly one ink anomaly, and does the eye land on it first? Does the image sit among the examples without standing out? Is there air around and between elements?
- If no rasterizer is available, the script says so: open `preview.html` with a browser tool if you have one, otherwise ask the user to open it.

Correct and re-run; one to three passes is normal.

### 8. Checklist, then deliver

- [ ] `viewBox="0 0 400 400"`, `role="img"`, no `width`/`height`, one line.
- [ ] First element: one full-frame `<rect>` in the family's light tone (transparent only if the user asked).
- [ ] Colours: only `#191B21`, `#FFFFFF`, the family accent, maybe `#C9CDD6`.
- [ ] One metaphor, nameable in one sentence.
- [ ] A series and an anomaly you can point to; the anomaly is in ink.
- [ ] Every pill has `rx = h/2`; every block has an `rx`; every stroke is round.
- [ ] Nothing under 3.5 stroke or 11 height; legible at 160px.
- [ ] No text except a justified giant number.
- [ ] Composition spans ~60–80% of the frame, margins 20–46 or deliberate overflow.
- [ ] 8–40 primitives (6–7 for a single strong gesture), < 3 KB; `check_svg.py` reports no ERROR.
- [ ] If animated: the §Animation recipe, `prefers-reduced-motion`, readable on the first frame.
- [ ] Seen next to the examples: you can't tell which one is new.

Your final message opens with these three lines, in the user's language, labels included:

```
File: `assets/<slug>.svg` — <family> (`<accent>` on `<light tone>`)
Image: <the object>, <what repeats>, <the element in ink>.
Alt text: "<one factual sentence in the page's language>"
```

The `Image` line is those three parts joined into one sentence — one full stop, at the end, under ~30 words:

- `Image: A version number above a list of changes, the two modified rows marked in ink.`
- `Image : Une semaine en cinq colonnes de créneaux blancs, deux rituels marqués en noir.`
- `Image: A knitted fabric of blue chevron rows, one row in ink between two white ones.`

Every other thing you want to say about the picture — an overflow, a link, a count, why you chose it — goes in the first paragraph after the three lines. The SVG carries no alt text, so the page needs the one you propose. Then add only what applies, one short paragraph each: a choice you made for the user (the family, when they had no preference), a step you could not do (no rasterizer: say you did not see the render), the PNG below, the offer to add the image to the corpus.

If the image is headed somewhere that doesn't display SVG — an email newsletter (Gmail and most Outlook versions don't), some social platforms, slide tools — say so and offer a PNG: `python3 <skill>/scripts/export_png.py path/to/new.svg --size 800`. If nobody can answer, export it next to the SVG and say so.

## Palette

| Role | Colour | Use |
|---|---|---|
| Ink | `#191B21` | focal point, "headline" number, structural strokes, markers, the element that breaks the pattern |
| Paper | `#FFFFFF` | secondary surfaces, text-line pills, counter-forms (centre of rings), card backgrounds |
| Neutral (rare) | `#C9CDD6` | "inactive" or intermediate segment, only when accent and white are both taken in the same sequence |

| Family | Accent (in the drawing) | Light background (first rect of the SVG) | Pastel (optional frame around, outside the SVG) |
|---|---|---|---|
| Blue | `#8FAEE0` | `#EAF1FA` | `#D5E2F6` |
| Green | `#7FBF97` | `#E9F4EC` | `#D2EAD9` |
| Pink | `#E79CB0` | `#FAECF0` | `#F6DAE1` |
| Yellow | `#DDBF4F` | `#FAF4DD` | `#F5EABB` |
| Lilac | `#B3A0E2` | `#F1EDFA` | `#E4D9F6` |

- **Never use the pastel or the light tone inside the drawing**: they are the ground, and shapes in them vanish.
- **Never two accents** in one illustration, not even "to show categories" — use ink, white and the neutral to tell things apart.
- Ink never dominates (≤ ~30% of the painted area) unless the black element *is* the single, small subject.
- The only transparency: **white at `opacity=".55"`** for a background halo behind a white shape.
- An existing series in the user's project settles the colour only when it uses a single family (step 4). For a new family (peach, sand…), where the background tone comes from, and the measured proportions of each example, see `references/palette.md`.

## Composition

- **Margins** 20–46px (recurring: 20, 24, 30, 34, 40, 44, 46) on the sides the composition is anchored to; the opposite side may stay wider — that is the imbalance. Nothing sits closer than 20px to any edge unless it deliberately overflows. **Overflow is a choice**: repeating patterns run edge to edge, list rows may exit on the right — use it to say "this continues".
- **No systematic centring or symmetry.** Anchor left or spread in columns, with deliberate imbalance (a badge top right of a big number; annotations leaving in three directions).
- **Rhythm**: steady, readable steps — 15 (layers), 44 (pattern rows), 50 (list rows, pattern columns), 70 (calendar columns), 84 (h=66 pill rows). Alternate offsets to give a list movement (x = 20 / 44 / 20 / 44). Vary lengths and heights inside a series; no two neighbouring pills share a length.
- **The anomaly rule**: exactly one element breaks the series and carries the meaning. Identify it before drawing; `references/metaphors.md` gives the series and the anomaly of every example.

- **Density**: the drawing spans ~60–80% of the square, with background visible around and between elements — except for full-frame patterns, where the air comes from the gaps in the pattern itself. The painted area itself stays at roughly 17–55% of the frame in the examples: if one solid shape (a screen, a card) fills most of the span, keep air inside it (gaps between its contents) and around it — or make the frame narrower and let some elements sit outside it. An image carried by strokes (a route, lanes, a flow) may paint a little less, down to ~12%, as long as its span stays at 60% or more and its main stroke is the full 9.

## Typography (exceptional)

Only **one number or short symbol**, never a word: `font-family="system-ui, -apple-system, 'Helvetica Neue', Arial, sans-serif" font-weight="700"`, very large (≈100–110) with tight `letter-spacing` (≈ −5 for 104), in ink. It becomes the dominant element; everything else goes quiet (white and accent pills). In a series, at most one illustration in six or seven.

## Animation (optional, rare)

Only when movement *is* the subject (a route being drawn, a flow); at most one illustration in three or four in a series. Reuse this recipe exactly:

```xml
<style>.r{stroke-dasharray:1;animation:d 7s cubic-bezier(.6,0,.2,1) infinite alternate}@keyframes d{0%,8%{stroke-dashoffset:1}80%,100%{stroke-dashoffset:0}}@media (prefers-reduced-motion:reduce){.r{animation:none}}</style>
<path class="r" pathLength="1" d="…" fill="none" stroke="#191B21" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
```

- `pathLength="1"` + `stroke-dasharray:1` makes it independent of the real length. Long (7s), back and forth, rests at both ends, soft curve.
- `.r` and `d` are global names once the SVG is inlined in an HTML page (an inline import, svgr) rather than loaded through `<img>`: two animated illustrations on one page would share them, and `.r` would reach the page. If the file may be inlined, suffix both with the slug (`.r-pnpm`, `@keyframes d-pnpm`).
- **Animate one path** — the one that carries the meaning; it is also the ink anomaly. If the subject branches (parallel jobs, a network), draw the other branches static in white or accent (stroke 7 suits several parallel lines) and keep ink and motion for the critical path. Four ink strokes drawing at once stop being an anomaly and push ink past its share.
- **Always** the `prefers-reduced-motion` block; with `animation:none` the stroke stays fully drawn, on purpose.
- The image must read **without** the stroke: screenshots and thumbnails often catch the first frame, empty. `preview.py` shows that first frame.
- Never rotation, bounce, blinking or colour change.

## Never

- Gradients, shadows, blurs, filters, masks, `<pattern>`.
- Outlines (`stroke`) around filled shapes — sole exception: the circled start point.
- More than one accent; pastel or light tone inside the drawing; any off-palette colour; pure black or arbitrary greys.
- Readable text (words, letters) — including shapes that accidentally read as a letter or digit — logos, icons from libraries (Material, Feather…), emoji.
- Pictograms, even hand-built: check marks, stars, hearts, padlocks, magnifying glasses. A state is shown with the catalogue's discs and rings (`references/shapes.md` §3) — that is what the ring motif is for.
- Realistic figuration: characters, hands, faces, objects in perspective, 3D, isometric.
- Unjustified sharp angles; strokes under 3.5; pills under 11 tall.
- `width`/`height` on the root, external fonts, embedded bitmaps, JS.
- Perfect symmetry and systematic centring.

## Growing the corpus

When the user is happy with a new illustration, offer to add it to `references/examples/`, with a row and a short section in the catalogue of `references/metaphors.md` and its measured row in `references/palette.md` (from `preview.py --all-stats`): the skill gets better with every image in the series. Past 10 examples, step 2 reads only the core set and the closest examples, so the catalogue row is what leads a later run to the new file — write it with the subject's words.
