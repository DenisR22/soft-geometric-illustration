# Soft geometric illustration

An agent skill that draws square SVG illustrations in one precise house style: flat, round, three inks on a pastel ground, one idea per image.

Give your agent a subject (an article title, a project, a feature) and it finds a single visual metaphor, draws it as a hand-minified SVG, lints it, renders it next to the reference drawings to check it fits the series, and hands you the file with a ready-to-use alt text.

<p>
  <img src="references/examples/knit.svg" width="150" alt="A knitted fabric of blue chevron rows, one row in ink between two white ones.">
  <img src="references/examples/changelog.svg" width="150" alt="A large version number above a list of changes, two rows marked in ink.">
  <img src="references/examples/annotated-button.svg" width="150" alt="A button pill with three annotation lines leaving in three directions.">
  <img src="references/examples/route-map.svg" width="150" alt="An ink route drawn across a map, between a lake and a mountain relief.">
  <img src="references/examples/segmented-names.svg" width="150" alt="Four pill rows cut into segments by slashes, one row inverted in ink.">
</p>
<p>
  <img src="references/examples/week.svg" width="150" alt="A week in five columns of white slots, two rituals marked in ink.">
  <img src="references/examples/3d-print.svg" width="150" alt="A printer nozzle laying layers in a vase profile, the top two layers in ink.">
  <img src="references/examples/token-pipelines.svg" width="150" alt="One ink token flowing through four pipes into four different shapes.">
  <img src="references/examples/feature-flags.svg" width="150" alt="A column of toggles, one ink toggle caught halfway.">
</p>

## Install

With the [skills CLI](https://www.npmjs.com/package/skills):

```bash
npx skills add DenisR22/soft-geometric-illustration --skill soft-geometric-illustration
```

Or by hand, for Claude Code:

```bash
git clone https://github.com/DenisR22/soft-geometric-illustration ~/.claude/skills/soft-geometric-illustration
```

Any agent that reads `SKILL.md` folders can use it. The scripts need Python 3 and nothing else.

## Use

Just ask for an image:

> Draw a cover for my article on pnpm workspaces.

> Il me faut une vignette pour l'étude de cas sur notre design system, en vert.

The skill triggers on requests for a square illustration, thumbnail, cover, card or tile image, in English or French. If the request only gives a title, the agent proposes two or three metaphors and asks which colour family you want, in a single question. Otherwise it decides and tells you what it chose.

You get one file, `assets/<slug>.svg` by default (or next to the illustrations your project already has), and a reply that opens with:

```
File: `assets/pnpm-workspaces.svg` — Blue (`#8FAEE0` on `#EAF1FA`)
Image: <the object>, <what repeats>, <the element in ink>.
Alt text: "<one factual sentence>"
```

## The style in seven rules

1. **One metaphor, one object.** A single thing that sums up the subject, never a scene.
2. **Interface without words.** Text becomes pills; you recognise a list, a label or a button without reading.
3. **Three inks.** Ink `#191B21`, white `#FFFFFF` and one accent. Neutral grey `#C9CDD6` only for an "inactive" state.
4. **White is paper, ink is the event.** Exactly one element breaks the series, and it is drawn in ink.
5. **Flat and geometric.** No gradient, shadow, outline or effect.
6. **Everything is round.** Generous radii, round caps and joins.
7. **Readable at 40%.** Pills at least 11px tall, strokes at least 3.5px, so the image survives at 160px.

### Colour families

| Family | Accent | Background |
|---|---|---|
| Blue | `#8FAEE0` | `#EAF1FA` |
| Green | `#7FBF97` | `#E9F4EC` |
| Pink | `#E79CB0` | `#FAECF0` |
| Yellow | `#DDBF4F` | `#FAF4DD` |
| Lilac | `#B3A0E2` | `#F1EDFA` |

Need another family? `scripts/derive_family.py` derives the accent and background from a pastel using the same ratios as the five official ones.

## What's in the folder

| Path | What it is |
|---|---|
| `SKILL.md` | The instructions the agent follows: framing, metaphor search, coordinates, SVG rules, checks, delivery |
| `references/shapes.md` | Measured sizes of every recurring shape (pills, blocks, rings, strokes) |
| `references/metaphors.md` | How each example was built, plus tested layouts for recurring subjects |
| `references/palette.md` | Palette rules and measured colour shares of each example |
| `references/examples/` | The reference drawings, the ground truth of the style |
| `scripts/check_svg.py` | Linter: palette, radii, stroke widths, pill heights, margins, budget, forbidden elements |
| `scripts/preview.py` | Lints, renders a contact sheet (new image at 400px and 160px next to the examples) and prints measurements |
| `scripts/export_png.py` | PNG export for places that don't display SVG (email newsletters, slides) |
| `scripts/derive_family.py` | Derives a new colour family |
| `evals/` | Test cases with graders for the skill-creator eval loop |
| `site/` | A small landing page presenting the skill |

The scripts use the standard library only. `preview.py` and `export_png.py` rasterize with whatever they find: cairosvg, rsvg-convert, resvg, Inkscape, a headless Chromium browser or macOS Quick Look. Without any of them, open the generated `preview.html` in a browser.

```bash
python3 scripts/check_svg.py path/to/image.svg
python3 scripts/preview.py path/to/image.svg --all-stats
python3 scripts/export_png.py path/to/image.svg --size 800
```

## Growing the series

When you like a new illustration, the agent offers to add it to `references/examples/` with its row in `metaphors.md` and `palette.md`. Every image added gives later runs one more reference to measure against.

## License

[MIT](LICENSE)
