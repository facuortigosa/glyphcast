from __future__ import annotations

import json

from glyphcast.core import GridResult
from glyphcast.exporters import to_json, to_python, to_typescript


def _sample_grid() -> GridResult:
    return GridResult(cols=2, rows=2, aspect=1.0, data=[0.1, 0.2, 0.3, 0.4])


def test_to_json_roundtrips_shape_and_data():
    parsed = json.loads(to_json(_sample_grid()))
    assert parsed["cols"] == 2
    assert parsed["rows"] == 2
    assert parsed["data"] == [0.1, 0.2, 0.3, 0.4]


def test_to_typescript_exports_named_const():
    out = to_typescript(_sample_grid(), var_name="MY_GRID")
    assert "export const MY_GRID" in out
    assert "cols: 2" in out
    assert "0.1, 0.2, 0.3, 0.4" in out


def test_to_python_exports_named_dict():
    out = to_python(_sample_grid(), var_name="MY_GRID")
    assert "MY_GRID = {" in out
    assert '"cols": 2' in out
