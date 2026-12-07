# Finding the metaphor

The metaphor is what makes an illustration good or forgettable. Geometry can be fixed by the linter; a vague idea cannot.

The method — three concrete objects, keep the one that draws in primitives, prefer the pun, define the series and the anomaly, one factual sentence — is step 3 of `SKILL.md`. This file is its casebook: how each example was built, and layouts that worked for subjects that come back.

## Catalogue — the examples, and how each was built

| File | Subject | Metaphor | Family | Construction |
|---|---|---|---|---|
| `knit.svg` | Design system uniting several brands | Knitted fabric in three yarns | blue | 8×9 chevrons via `<use>`, stroke 11, rows accent / white / ink |
| `changelog.svg` | Automatic version log | Version number + list of changes | green | Giant "2.14", badge, 4 rows of bullet + 2 pills |
| `annotated-button.svg` | Component specification | Annotated button | pink | Button pill h=84, 3 annotation lines with rings, 4 labels |
| `route-map.svg` | Route-planning tool | Route on a map + relief | yellow | 2 white blobs (lake + halo), accent relief, animated ink route, start/end |
| `segmented-names.svg` | Naming convention (tokens) | Names cut into segments | blue | 4 pills h=66, dot + segments split by slashes |
| `week.svg` | Team rituals | A week in columns | green | 5 accent headers, white blocks of varied heights, 2 ink blocks |
| `3d-print.svg` | 3D-printed parts | Nozzle + layers | yellow | Rail, head, tip, 15 layers h=11 in a vase profile, build plate |
| `token-pipelines.svg` | Design tokens through several pipelines | One token, several forms | blue | Ink source disc, 4 white pipes (stroke 9), 4 accent output shapes + white name pills |
| `feature-flags.svg` | Feature flags, progressive rollout | A column of toggles, one caught halfway | lilac | 5 rows: label pills + toggle 80×44 with knob r=15; on / off swap accent and white; the ink toggle halfway |

### knit.svg — blue
- **Series**: 9 rows × 8 chevrons (`M9 7 25 37 41 7`, stroke 11, round caps and joins), 50px columns, 44px rows from y=2, edge to edge.
- **Anomaly**: one ink row (y=178) framed by two white rows (y=134, y=222); the six other rows are accent.
- **Why it works**: the name is the pun; the full-frame pattern is the fabric; the dark row reads as "the thread that ties brands together".
- **Technique**: one `<defs>` path, each row a `<g stroke="…">` of `<use>`. 2.7 KB — the top of the budget, because of 72 repeats.

### changelog.svg — green
- **Series**: 4 list rows at 50px steps (cy = 196, 246, 296, 346): bullet r=15 at x=50, then a white pill + an accent pill (h=18, 10px gap) from x=84. White lengths 150 / 96 / 180 / 120, accent lengths 70 / 120 / 44 / 84.
- **Anomaly**: the two lower bullets are "changed" (ink + white centre) under two "added" (accent + ink cross).
- **Dominant**: the giant "2.14" (x=34, y=128, 104px, −5 letter-spacing) — the rare typographic illustration of the series. The 80×34 accent badge top right unbalances it on purpose.

### annotated-button.svg — pink
- **Object**: a white button pill 260×84 (x=70, y=158) — the only big volume — holding an accent icon block 36×36 rx=10 and an ink label pill 140×20.
- **Annotations**: three stroke-4 lines leaving in three directions (up from the icon, down from the label, up from the button's top-right corner), each starting on an anchor ring (r=9 ink + r=3.5 white).
- **Labels**: stacked ink + accent pills h=16 (96 + 60 top left; 110 + 150 bottom right), plus a single ink pill (88) at top. Spec documents are ink-heavy: ink 30% of the painted area, the upper bound of the series.

### route-map.svg — yellow, animated
- **Ground**: a white blob (lake) with a larger offset halo at `opacity=".55"`; an accent sawtooth relief along the bottom edge.
- **Gesture**: one ink route, stroke 9, wide Bézier curves, drawn by the animation recipe; start = white circle r=13 with ink stroke 7, end = solid ink r=13.
- **Why only 6 primitives works**: one strong gesture carries the image. The first frame (route not drawn) still reads as a map: lake, relief, two points.

### segmented-names.svg — blue
- **Series**: 4 pill rows 336×66 at 84px steps (y = 38, 122, 206, 290), x alternating 20 / 44 so the second and fourth rows push toward the right edge — one segment overflows (x=352, w=50).
- **Content per row**: a row dot r=19 at x+33, then segments (h=18) split by slashes (`l-8 26`, stroke 3.5): ink first segment, neutral middle segments, accent last segment — the one illustration where the neutral is needed, because ink, white and accent are all taken by the sequence.
- **Anomaly**: row 3 is an ink pill with its content inverted (white dot, white first segment, white slashes).

### week.svg — green
- **Grid**: 5 columns, width 60, 70px steps (x = 30 … 310); accent headers 60×56 rx=14 at y=40.
- **Series**: white blocks rx=14 of varied heights (60–96) placed irregularly — some days are full, some empty.
- **Anomaly**: two ink blocks — one very tall (Wednesday, 150) and one short at the bottom (Friday) — the rituals.

### 3d-print.svg — yellow
- **Machine**: white rail pill 280×12 (y=54), ink head block 56×54 rx=12 off-centre (x=198), ink triangular tip `M226 118l-16-26h32z` — the one justified sharp angle.
- **Series**: 15 layers h=11 rx=5.5 at 15px steps, centred on x=200, widths following a vase profile (computed — see `shapes.md` §8), on a white build plate 308×18.
- **Anomaly**: the two top layers in ink — the ones being printed right under the nozzle.

### token-pipelines.svg — blue
- **Source**: an ink disc r=40 at (80, 148) — the token, the single ink element.
- **Pipes**: 4 white strokes 9 grouped in one `<g>`, leaving the disc's centre and ending at x=226 on rows y = 60, 148, 236, 324 (88px steps). The curved ones are one `C` with handles at half the distance (`M80 148C133 148 133 60 186 60H226`); the source sits on row 2, so the fan is lopsided (one up, one straight, two down).
- **Series**: the same token coming out in 4 accent forms from x=240 — disc r=28, block 56×56 rx=14, pill 96×34, vertical pill 36×68 — three of them followed by a white name pill h=18 (50 / 34 / 64), so the rows don't repeat.
- **Why it works**: "same value, one format per platform" read as the same colour in different shapes. Carried by strokes, it paints only 15% of the frame — the main strokes are the full 9.
- **Tried and dropped**: a small accent "transform step" pill on each pipe — it added noise without adding meaning.

### feature-flags.svg — lilac
- **Series**: 5 rows at 70px steps (toggle tops y = 38 … 318). On the left, label pills h=20 from x=40 — white, often followed by an accent "word" (white lengths 130 / 84 / 170 / 110 / 100). On the right, a toggle 80×44 rx=22 (x=280) with a knob r=15 inset 7px.
- **Two states in two inks**: on = accent track + white knob at the right; off = white track + accent knob at the left. Swapping the two inks tells the states apart without the neutral.
- **Anomaly**: row 4 — an ink toggle with its knob halfway, behind an ink label: the flag being rolled out.
- **Why it works**: the toggle is the literal object of the subject and the halfway knob is the pun on "progressive rollout". The toggle grew from the badge size (h=34) to h=44 so that it still reads at 160px.

## Patterns for recurring subject shapes

Some subjects come back in many forms. These layouts were worked out in test runs; start from them instead of drafting from scratch.

### One thing shared by many (a shared package, a platform, a hub, a single source of truth)

The many are the series; the one they share is the ink anomaly. Two layouts read well at 160px:

- **One-sided fan**: an ink block (the shared thing) on one side, curved accent strokes (width 7) fanning out to a stacked column of white text pills on the other side, one pill per "many". Keep the fan on one side only.
- **Base or rail**: the many as a row or grid of white cards, each tied by a short vertical stroke to one ink bar below them — like boards plugged into a bus.

Avoid: a full radial fan (reads as a clock or a sun), the many mirrored on both sides of the hub (reads as a bar chart or a waveform), a row of accent-filled cards (reads as batteries). Don't try to draw the count literally if it costs legibility — 12 apps can be 8 pills that clearly "continue".

### Parallel work with one bottleneck (pipelines, concurrent jobs, a critical path)

A start ring (white, ink stroke 7) splitting into 3–4 lanes that rejoin on an ink end dot. Lanes are static accent strokes (width 7), each carrying a white job pill of a different length; the longest job — the critical path — is an ink pill on an ink stroke (width 9). If the image is animated, only that ink path moves (the animation recipe). The lanes stay readable on the first frame.

### Checking, auditing, validating (audits, QA, reviews, checklists)

A list or a screen whose rows carry state markers from the catalogue — never a drawn check mark. Use the ring motif for states: e.g. passed = accent ring (accent disc + white centre), not yet checked = white disc, and the one row that matters — the priority finding, the failing check — gets the ink ring and is the ink anomaly. Keep ink off the passing rows, or it stops being the event.

## Objects that draw well in primitives

Use this vocabulary when listing candidate objects; each is buildable from the bricks in `shapes.md`.

- **Interface pieces**: list rows, a text field, a button, a tag or badge, a toggle, a slider, a progress bar, a tab bar, a search field with results, a card stack, a modal over a page, a table of pill rows.
- **Time and order**: a week or month grid, a timeline rail with rings, steps on a track, a stack of versions, a queue of blocks.
- **Quantities**: bars of different heights, a gauge arc, stacked layers, a waveform of vertical pills, dots in a grid where one is filled.
- **Flows**: a route between two points, nodes joined by a thick stroke, a pipe with segments, an arrow made of a rounded chevron.
- **Physical objects, flattened**: a tool head and its output, a fabric or weave, a map with water and relief, a shelf of boxes, a folder with tabs, an envelope (block + chevron stroke), a stamp grid.

Things that **don't** draw well here: people, hands, faces, animals, logos, pictograms (check marks, stars, hearts, padlocks, magnifying glasses), anything recognisable only by its texture or its perspective, abstract concepts drawn "as themselves" (a light bulb for "idea", a handshake for "partnership"). When the obvious image is one of these, go back to step 1 and look for what the subject *produces*.

## Adding to the catalogue

When a new illustration is accepted, add its file to `references/examples/` and a row + a short section here: subject, metaphor, family, series, anomaly, and the one technique worth remembering.
