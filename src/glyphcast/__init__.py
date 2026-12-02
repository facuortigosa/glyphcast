"""glyphcast — turn an image into a brightness grid for glyph/ASCII-style rendering."""

from .core import GridResult, generate_grid

__version__ = "0.1.0"
__all__ = ["GridResult", "__version__", "generate_grid"]
