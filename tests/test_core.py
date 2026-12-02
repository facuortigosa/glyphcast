from __future__ import annotations

import pytest
from PIL import Image

from glyphcast.core import GridResult, generate_grid


def _gradient_image(width: int = 200, height: int = 300) -> Image.Image:
    """A deterministic synthetic image — no real photos needed for tests."""
    img = Image.new("L", (width, height))
    pixels = img.load()
    for y in range(height):
        for x in range(width):
            pixels[x, y] = (x * 255) // width
    return img.convert("RGB")


def test_grid_shape_matches_cols_and_derived_rows():
    img = _gradient_image(200, 300)
    grid = generate_grid(img, cols=20, char_aspect=0.55)

    assert grid.cols == 20
    expected_rows = round(20 * (300 / 200) * 0.55)
    assert grid.rows == expected_rows
    assert len(grid.data) == grid.cols * grid.rows


def test_brightness_values_are_normalized():
    img = _gradient_image()
    grid = generate_grid(img, cols=30)

    assert all(0.0 <= v <= 1.0 for v in grid.data)
    # left edge of our gradient is black, right edge is near-white
    first_row = grid.data[: grid.cols]
    assert first_row[0] < first_row[-1]


def test_aspect_reflects_crop_not_full_image():
    img = _gradient_image(400, 400)
    crop = (0, 0, 400, 200)  # a 2:1 region out of a square image
    grid = generate_grid(img, cols=40, crop=crop)

    assert grid.aspect == pytest.approx(2.0)


def test_rejects_zero_size_crop():
    img = _gradient_image()
    with pytest.raises(ValueError):
        generate_grid(img, cols=10, crop=(0, 0, 0, 100))


def test_grid_result_validates_data_length():
    with pytest.raises(ValueError):
        GridResult(cols=3, rows=3, aspect=1.0, data=[0.0] * 5)
