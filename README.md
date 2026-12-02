# glyphcast

Turn an image into a downsampled **brightness grid** — a small matrix of numbers between 0 and 1 — exported as TypeScript, JSON, or Python. Built to drive glyph/ASCII-style visuals (matrix-rain reveals, halftone portraits, terminal art) **without ever shipping the source image itself**.

![sample input](examples/sample_input.png) → ![sample preview](examples/sample_preview.png)

## Why

I built this for a "Matrix-style" face reveal on my personal portfolio: a canvas full of falling `0`s and `1`s that gradually locks into a portrait made entirely of glyphs. The brightness of each glyph had to come from a real photo — but I didn't want to ship a selfie as a static asset in a public repo, or load an image client-side at runtime just to read its pixels.

The fix: do the image → brightness conversion **once, offline**, and ship only the derived numbers. At typical output resolutions (40–100 columns) the grid is lossy enough that it can't be used to reconstruct the original photo — it's a coarse luminance impression, not an image copy. The frontend component then just imports a plain data module and never touches a `<img>`, a `fetch`, or a `canvas.drawImage` of a real photo.

This repo is the standalone CLI/library half of that project — generic enough to be useful for anything that wants "image brightness, as data."

## Install

```bash
pip install -e .
# or, for development:
pip install -e ".[dev]"
```

Requires Python 3.10+ and [Pillow](https://pypi.org/project/pillow/).

## CLI usage

```bash
glyphcast input.jpg output.ts --cols 70
```

Format is inferred from the output extension (`.ts`, `.json`, `.py`), or set explicitly:

```bash
glyphcast input.jpg output.json --format json --cols 50
```

Crop out background before sampling (`left,top,right,bottom` in source pixels) — strongly recommended, since it spends the grid's limited resolution on the subject instead of empty background:

```bash
glyphcast portrait.jpg face.ts --cols 70 --crop 50,10,330,400
```

Save a preview PNG of exactly what was sampled, to sanity-check the crop/resolution before committing to it:

```bash
glyphcast portrait.jpg face.ts --cols 70 --preview preview.png
```

Full options:

```
glyphcast INPUT OUTPUT [--cols N] [--crop L,T,R,B] [--char-aspect F]
                       [--format {ts,json,py}] [--var-name NAME] [--preview PATH]
```

## Library usage

```python
from PIL import Image
from glyphcast import generate_grid
from glyphcast.exporters import to_typescript

image = Image.open("portrait.jpg")
grid = generate_grid(image, cols=70, crop=(50, 10, 330, 400))

print(grid.cols, grid.rows, grid.aspect)
Path("face.ts").write_text(to_typescript(grid, var_name="FACE_GRID"))
```

## Output shape

Every format carries the same four fields:

| field    | meaning                                                              |
| -------- | --------------------------------------------------------------------- |
| `cols`   | grid width, as requested                                              |
| `rows`   | derived from the image's aspect ratio + `char_aspect` correction       |
| `aspect` | `width / height` of the source crop — use this for correct on-screen sizing, it is **not** `cols / rows` since monospace character cells aren't square |
| `data`   | flat, row-major array of brightness values in `[0, 1]`, length `cols * rows` |

### Example (`examples/sample_output.ts`, generated from `examples/sample_input.png`)

```ts
export const FACE_GRID = {
  cols: 60,
  rows: 41,
  aspect: 0.8,
  data: [0.067, 0.067, 0.067, /* ... */],
} as const;
```

## Why `char_aspect`?

Monospace character glyphs are taller than they are wide. If you sample rows naively from the image's pixel aspect ratio and then draw one glyph per cell at a square cell size, the result looks vertically stretched. `--char-aspect` (default `0.55`) shrinks the row count to compensate, so a grid rendered with `aspect`-ratio-correct cell sizing reproduces the original proportions. Tune it visually for your font if `0.55` looks off.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

Tests use a synthetic, generated gradient image — no personal photos are needed to run or verify the test suite.

## License

MIT — see [LICENSE](LICENSE).
