"""Core image -> brightness-grid conversion, decoupled from CLI/export concerns."""

from __future__ import annotations

from dataclasses import dataclass, field

from PIL import Image

CropBox = tuple[int, int, int, int]  # left, top, right, bottom


@dataclass(frozen=True)
class GridResult:
    """A downsampled brightness grid derived from an image.

    This is intentionally lossy: at typical resolutions (40-100 columns)
    the source image cannot be reconstructed from this data, only a coarse
    luminance impression of it — which is the point when the output is meant
    to feed a glyph/ASCII-style visual rather than to store the image itself.
    """

    cols: int
    rows: int
    aspect: float  # width / height of the source crop, for correct on-screen sizing
    data: list[float] = field(repr=False)  # row-major, length == cols * rows, each in [0, 1]

    def __post_init__(self) -> None:
        if len(self.data) != self.cols * self.rows:
            raise ValueError(
                f"data has {len(self.data)} values, expected cols*rows = {self.cols * self.rows}"
            )


def generate_grid(
    image: Image.Image,
    cols: int = 70,
    *,
    crop: CropBox | None = None,
    char_aspect: float = 0.55,
    precision: int = 3,
) -> GridResult:
    """Downsample ``image`` into a ``cols``-wide grid of normalized brightness values.

    Args:
        image: Source image. Any mode is accepted; it is converted to grayscale.
        cols: Number of columns in the output grid. Rows are derived from the
            image's aspect ratio so the grid isn't stretched.
        crop: Optional ``(left, top, right, bottom)`` box (in source pixels) to
            crop before downsampling — useful to discard background/clothing
            and spend more of the grid's resolution on the subject.
        char_aspect: Correction factor for monospace character cells, which are
            taller than they are wide. Lower values produce fewer rows (more
            "squashed" sampling) to compensate. ~0.5-0.6 suits most monospace
            fonts; tune it visually if your rendering looks stretched.
        precision: Decimal places to round brightness values to, to keep
            exported data compact.

    Returns:
        A :class:`GridResult` with ``cols`` columns, derived ``rows``, the
        source crop's aspect ratio, and the flattened, row-major brightness
        data.
    """
    gray = image.convert("L")
    if crop is not None:
        gray = gray.crop(crop)

    width, height = gray.size
    if width == 0 or height == 0:
        raise ValueError("image (after crop) has zero width or height")

    rows = max(1, round(cols * (height / width) * char_aspect))

    small = gray.resize((cols, rows), Image.LANCZOS)
    # Pillow >= 14 renamed getdata() to get_flattened_data(); support both.
    get_pixels = getattr(small, "get_flattened_data", small.getdata)
    data = [round(p / 255, precision) for p in get_pixels()]

    aspect = round(width / height, 4)
    return GridResult(cols=cols, rows=rows, aspect=aspect, data=data)
