"""Command-line interface: image in, grid data out."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image

from .core import generate_grid
from .exporters import EXPORTERS


def _parse_crop(value: str) -> tuple[int, int, int, int]:
    parts = value.split(",")
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("crop must be 'left,top,right,bottom'")
    try:
        left, top, right, bottom = (int(p) for p in parts)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("crop values must be integers") from exc
    return left, top, right, bottom


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="glyphcast",
        description=(
            "Convert an image into a downsampled brightness grid, exported as "
            "TypeScript, JSON, or Python — ready to drive glyph/ASCII-style "
            "visuals (matrix rain reveals, halftone portraits, etc.) without "
            "ever shipping the source image itself."
        ),
    )
    parser.add_argument("input", type=Path, help="source image path")
    parser.add_argument("output", type=Path, help="output file path")
    parser.add_argument(
        "--cols", type=int, default=70, help="grid width in columns (default: 70)"
    )
    parser.add_argument(
        "--crop",
        type=_parse_crop,
        default=None,
        help="left,top,right,bottom in source pixels, to discard background before sampling",
    )
    parser.add_argument(
        "--char-aspect",
        type=float,
        default=0.55,
        help="monospace cell correction factor, ~0.5-0.6 for most fonts (default: 0.55)",
    )
    parser.add_argument(
        "--format",
        choices=sorted(EXPORTERS),
        default=None,
        help="output format; inferred from the output file's extension if omitted",
    )
    parser.add_argument(
        "--var-name",
        default="FACE_GRID",
        help="exported constant/dict name for the ts/py formats (default: FACE_GRID)",
    )
    parser.add_argument(
        "--preview",
        type=Path,
        default=None,
        help="also save a PNG preview of exactly what was sampled, for a quick sanity check",
    )
    return parser


def _infer_format(output: Path, explicit: str | None) -> str:
    if explicit:
        return explicit
    suffix = output.suffix.lstrip(".").lower()
    if suffix in EXPORTERS:
        return suffix
    raise SystemExit(
        f"Can't infer format from '{output.name}' — pass --format {{{','.join(EXPORTERS)}}}"
    )


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if not args.input.exists():
        print(f"error: input file not found: {args.input}", file=sys.stderr)
        return 1

    image = Image.open(args.input)
    grid = generate_grid(
        image, cols=args.cols, crop=args.crop, char_aspect=args.char_aspect
    )

    fmt = _infer_format(args.output, args.format)
    rendered = EXPORTERS[fmt](grid, args.var_name) if fmt != "json" else EXPORTERS[fmt](grid)
    args.output.write_text(rendered)
    print(f"wrote {grid.cols}x{grid.rows} grid ({fmt}) -> {args.output}")

    if args.preview:
        gray = image.convert("L")
        if args.crop:
            gray = gray.crop(args.crop)
        small = gray.resize((grid.cols, grid.rows), Image.LANCZOS)
        scale = max(1, 480 // grid.cols)
        small.resize((grid.cols * scale, grid.rows * scale), Image.NEAREST).save(args.preview)
        print(f"wrote preview -> {args.preview}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
